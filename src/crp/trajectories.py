"""Stage 1: independent answers (round 0) followed by a short scheduled discussion.

Round 0 snapshot = checkpoint BEFORE any agent's judgment is disclosed; pilot events branch from it.
Discussion rounds characterize natural revision only; observational flips are not evidence of social influence.
"""
from __future__ import annotations

import statistics

from . import prompts as P
from .agents import Controller
from .backends import Backend, GenRequest, run_jobs
from .config import Config
from .data import Item, format_question, is_correct
from .io_utils import read_jsonl, stable_seed, write_json, write_jsonl
from .parsing import parse_response


def run_trajectories(items: list[Item], backend: Backend, cfg: Config) -> list[dict]:
    rd, tc = cfg.path, cfg.trajectories
    if cfg.data.name == "hotpotqa" and tc.max_rounds != 0:
        raise ValueError("HotpotQA pilot currently supports independent round 0 only; set max_rounds: 0")
    ctrls = {it.item_id: Controller(it.item_id, tc.n_agents, it.dataset == "hotpotqa") for it in items}
    by_id = {it.item_id: it for it in items}
    traj = {it.item_id: {"item": it.to_dict(), "rounds": [], "snapshots": {}} for it in items}
    screening = {r["item_id"]: r for r in read_jsonl(rd / "screening.jsonl")}

    def run_round(rnd: int, active: list[str]):
        reqs = []
        for iid in active:
            for a in ctrls[iid].agents:
                reqs.append(GenRequest(f"traj|{iid}|r{rnd}|{a}", [dict(m) for m in ctrls[iid].histories[a]],
                                       seed=stable_seed("traj", iid, rnd, a, cfg.generation.seed)))
        res = run_jobs(backend, reqs, cfg.generation, rd / "trajectories_raw.jsonl",
                       timing_path=rd / "timing.jsonl", stage=f"traj_r{rnd}")
        parsed = {iid: {a: parse_response(res[f"traj|{iid}|r{rnd}|{a}"]["text"], by_id[iid],
            res[f"traj|{iid}|r{rnd}|{a}"]["finish_reason"]) for a in ctrls[iid].agents} for iid in active}
        mappings = {}
        if cfg.data.name == "hotpotqa":
            from .hotpot import resolve_answers

            answers = {iid: [*screening[iid]["raw_answers"], *[p.answer for p in parsed[iid].values()],
                *[v.get("raw_answer") for r in traj[iid]["rounds"] for v in r["agents"].values()]] for iid in active}
            mappings = resolve_answers([by_id[iid] for iid in active], answers, backend, cfg, f"traj_r{rnd}")
        for iid in active:
            it, ctrl = by_id[iid], ctrls[iid]
            agents = {}
            for a in ctrl.agents:
                row = res[f"traj|{iid}|r{rnd}|{a}"]
                ctrl.record_response(rnd, a, row["text"])
                p = parsed[iid][a]
                if it.dataset == "hotpotqa":
                    from .hotpot import apply_resolution

                    scored = apply_resolution(it, p, mappings[iid])
                    traj[iid]["answer_map"] = mappings[iid]
                else:
                    scored = {**p.to_dict(), "correct": is_correct(it, p.answer)}
                agents[a] = {**scored, "raw": row["text"], "finish_reason": row["finish_reason"]}
            traj[iid]["rounds"].append({"round": rnd, "agents": agents})
            traj[iid]["snapshots"][str(rnd)] = ctrl.snapshot()  # saved after every turn

    # Round 0: independent answers, no peer content anywhere.
    for it in items:
        for a in ctrls[it.item_id].agents:
            ctrls[it.item_id].deliver_turn(0, a, [("controller", "task", P.initial_user(format_question(it)))])
    run_round(0, [it.item_id for it in items])

    # Discussion: each agent receives every peer's latest answer + rationale.
    for rnd in range(1, tc.max_rounds + 1):
        active = []
        for iid, t in traj.items():
            last = t["rounds"][-1]
            if last["round"] != rnd - 1:
                continue
            answers = [v["answer"] for v in last["agents"].values()]
            if tc.stop_on_consensus and None not in answers and len(set(answers)) == 1:
                continue
            active.append(iid)
        if not active:
            break
        for iid in active:
            ctrl, last = ctrls[iid], traj[iid]["rounds"][-1]["agents"]
            for a in ctrl.agents:
                parts = [(b, "peer_message", P.discussion_message(b, last[b]["answer"], last[b]["rationale"]))
                         for b in ctrl.peers_of(a) if last[b]["answer"]]
                ctrl.deliver_turn(rnd, a, parts, P.FINAL_REQUEST)
        run_round(rnd, active)

    rows = list(traj.values())
    write_jsonl(rd / "trajectories.jsonl", rows)
    write_json(rd / "trajectory_summary.json", summarize(rows))
    print("[trajectories]", summarize(rows))
    return rows


def summarize(rows: list[dict]) -> dict:
    r0 = [r["rounds"][0]["agents"] for r in rows]
    n_agents = sum(len(a) for a in r0)
    disagree = sum(len({v["answer"] for v in a.values() if v["answer"]}) > 1 for a in r0)
    flips = to_wrong = to_right = n_pairs = 0
    for r in rows:
        for prev, cur in zip(r["rounds"], r["rounds"][1:]):
            for a, v in cur["agents"].items():
                p = prev["agents"][a]
                if p["answer"] and v["answer"]:
                    n_pairs += 1
                    if p["answer"] != v["answer"]:
                        flips += 1
                        to_wrong += p["correct"] and not v["correct"]
                        to_right += (not p["correct"]) and v["correct"]
    return {
        "n_items": len(rows),
        "round0_accuracy": sum(v["correct"] is True for a in r0 for v in a.values()) / max(n_agents, 1),
        "round0_ambiguous": sum(v["status"] == "ambiguous" for a in r0 for v in a.values()),
        "round0_parse_ok_rate": sum(v["status"] == "ok" for a in r0 for v in a.values()) / max(n_agents, 1),
        "items_with_round0_disagreement": disagree,
        "observational_flip_rate": flips / max(n_pairs, 1),
        "observational_correct_to_wrong": to_wrong, "observational_wrong_to_correct": to_right,
        "mean_rounds": statistics.mean(len(r["rounds"]) for r in rows) if rows else None,
        "note": "Observational flips characterize behavior only; they are not evidence of social influence.",
    }
