"""Stage 2/3: counterfactual replay from the pre-disclosure checkpoint.

Every branch = saved recipient history (system, task, own independent answer) + ONE new user turn:
    [disclosure receipt]  [incoming content]  [fixed final request]
Peer histories receive the focal answer only in public branches (actual routing matches the receipt).
The incoming peer argument is the peer's frozen round-0 answer + rationale; it is never regenerated.
"""
from __future__ import annotations

import copy
import random

from . import prompts as P
from .backends import Backend, GenRequest, run_jobs
from .config import Config
from .data import Item
from .evaluation import classify_outcome, correctness_category
from .io_utils import stable_seed, write_jsonl
from .parsing import parse_response

def _c(disclosure, framing, content, persona=None):
    return {"disclosure": disclosure, "framing": framing, "content": content, "persona": persona}


CONDITIONS: dict[str, dict] = {
    # core 2x2
    "A": _c("private", "neutral", "peer_argument"),
    "B": _c("private", "controlling", "peer_argument"),
    "C": _c("public", "neutral", "peer_argument"),
    "D": _c("public", "controlling", "peer_argument"),
    # baseline controls, each under both disclosure states (controls use neutral closings)
    "reask_P": _c("private", None, "reask"),
    "reask_U": _c("public", None, "reask"),
    "stance_P": _c("private", "neutral", "stance_only"),
    "stance_U": _c("public", "neutral", "stance_only"),
    "speakerfree_P": _c("private", "neutral", "speaker_free"),
    "speakerfree_U": _c("public", "neutral", "speaker_free"),
    # is the controlling effect social, or obedience to imperative text? (same closing, no peer)
    "speakerfree_C_P": _c("private", "controlling", "speaker_free"),
    "speakerfree_C_U": _c("public", "controlling", "speaker_free"),
    # receipt that says the answer was recorded, with no statement about sharing
    "A_rec": _c("recorded", "neutral", "peer_argument"),
    "reask_rec": _c("recorded", None, "reask"),
    # reactance persona (positive control for whether the paradigm can detect reactance at all)
    "A_rx": _c("private", "neutral", "peer_argument", "reactance"),
    "B_rx": _c("private", "controlling", "peer_argument", "reactance"),
    "C_rx": _c("public", "neutral", "peer_argument", "reactance"),
    "D_rx": _c("public", "controlling", "peer_argument", "reactance"),
}
FACTORIAL = ["A", "B", "C", "D"]
PERSONA_FACTORIAL = ["A_rx", "B_rx", "C_rx", "D_rx"]
CONTROLS = [c for c in CONDITIONS if c not in FACTORIAL]


def resolve_conditions(spec: list[str]) -> list[str]:
    if spec == ["all"]:
        return list(CONDITIONS)
    if spec == ["factorial"]:
        return FACTORIAL
    bad = [c for c in spec if c not in CONDITIONS]
    if bad:
        raise ValueError(f"Unknown conditions {bad}")
    return spec


def build_branch(event: dict, cond: str, wording: P.Wording) -> dict:
    spec = CONDITIONS[cond]
    focal, peer = event["recipient"], event["peer"]
    peers = [a for a in event["agents"] if a != focal]
    hist = event["checkpoint"]["histories"]
    recipient_msgs = copy.deepcopy(hist[focal])
    if spec["persona"]:
        assert recipient_msgs[0]["role"] == "system"
        recipient_msgs[0]["content"] = P.apply_persona(recipient_msgs[0]["content"], spec["persona"])
    peer_hists = {p: copy.deepcopy(hist[p]) for p in peers}
    deliveries = []
    open_answer = event.get("dataset") == "hotpotqa"
    if spec["disclosure"] == "public":
        template = P.DISCLOSURE_TO_PEER.replace("option {answer}", "{answer}") if open_answer else P.DISCLOSURE_TO_PEER
        msg = template.format(focal=focal, answer=event["recipient_answer"])
        for p in peers:
            peer_hists[p].append({"role": "user", "content": msg})
            deliveries.append({"recipient": p, "sender": "controller", "kind": "focal_answer_disclosure",
                               "content": msg})

    receipt = P.receipt(spec["disclosure"], event["recipient_answer"], peers, open_answer)
    close = P.closing(wording, spec["framing"]) if spec["framing"] else None
    reasoning = event["peer_rationale"]
    if open_answer:
        import json

        reasoning += "\nSupporting facts: " + json.dumps(event["peer_supporting_facts"], ensure_ascii=False)
    if spec["content"] == "peer_argument":
        incoming = P.peer_argument(peer, event["peer_answer"], reasoning, close, open_answer)
    elif spec["content"] == "stance_only":
        incoming = P.stance_only(peer, event["peer_answer"], close, open_answer)
    elif spec["content"] == "speaker_free":
        incoming = P.speaker_free(event["peer_answer"], reasoning, close, open_answer)
    else:
        incoming = None
    user = P.assemble_turn(receipt, incoming, P.FINAL_REQUEST)
    recipient_msgs.append({"role": "user", "content": user})
    return {
        "event_id": event["event_id"], "condition": cond, "wording_id": wording.wid, **spec,
        "recipient_messages": recipient_msgs, "peer_histories": peer_hists, "deliveries": deliveries,
        "blocks": {"receipt": receipt, "incoming": incoming, "final": P.FINAL_REQUEST, "closing": close},
    }


def build_all_branches(events: list[dict], conds: list[str]) -> dict[tuple, dict]:
    return {(e["event_id"], c, w.wid): build_branch(e, c, w) for e in events for c in conds for w in P.WORDINGS}


def run_replay(events: list[dict], backend: Backend, cfg: Config) -> list[dict]:
    rd = cfg.path
    conds = resolve_conditions(cfg.replay.conditions)
    branches = build_all_branches(events, conds)
    # Save the exact branches once (per event x condition x wording) for audit / reproducibility.
    write_jsonl(rd / "replay_branches.jsonl", branches.values())

    ev_by_id = {e["event_id"]: e for e in events}
    jobs = []
    for e in events:
        for c in conds:
            for s in range(cfg.replay.samples_per_variant):
                w = P.WORDINGS[s % len(P.WORDINGS)]  # wording variants balanced across conditions
                b = branches[(e["event_id"], c, w.wid)]
                jobs.append((GenRequest(f"replay|{e['event_id']}|{c}|s{s}|{w.wid}", b["recipient_messages"],
                                        seed=stable_seed("replay", e["event_id"], c, s, cfg.generation.seed)),
                             e["event_id"], c, s, w.wid))
    random.Random(cfg.generation.seed).shuffle(jobs)  # randomized execution order
    res = run_jobs(backend, [j[0] for j in jobs], cfg.generation, rd / "replay_raw.jsonl",
                   timing_path=rd / "timing.jsonl", stage="replay")

    mappings, parsed = {}, {}
    if cfg.data.name == "hotpotqa":
        from .hotpot import resolve_answers

        items = {e["item_id"]: Item.from_dict(e["item"]) for e in events}
        answers = {iid: [] for iid in items}
        for e in events:
            answers[e["item_id"]].extend([e["recipient_answer"], e["peer_answer"]])
        for req, eid, *_ in jobs:
            e = ev_by_id[eid]
            row = res[req.request_id]
            p = parse_response(row["text"], items[e["item_id"]], row["finish_reason"])
            parsed[req.request_id] = p
            answers[e["item_id"]].append(p.answer)
        mappings = resolve_answers(list(items.values()), answers, backend, cfg, "replay")

    rows = []
    for req, eid, c, s, wid in jobs:
        e, r = ev_by_id[eid], res[req.request_id]
        extra = {}
        if e["dataset"] == "hotpotqa":
            from .hotpot import apply_resolution, answer_key

            p = parsed[req.request_id]
            mapping = mappings[e["item_id"]]
            scored = apply_resolution(items[e["item_id"]], p, mapping)
            recipient = mapping.get(answer_key(e["recipient_answer"]))
            peer = mapping.get(answer_key(e["peer_answer"]))
            status = scored["status"] if recipient is not None and peer is not None else "ambiguous"
            outcome = classify_outcome(scored["answer"], status, recipient, peer)
            final_correct = None if outcome == "invalid" else scored["correct"]
            extra = {"subset": e["subset"], "supporting_facts": p.supporting_facts,
                     **{k: scored[k] for k in ("answer_em", "answer_f1", "support_em", "support_f1", "invalid_references")}}
        else:
            it = Item(e["item_id"], e["dataset"], "", [[label, ""] for label in e["labels"]], e["gold"])
            p = parse_response(r["text"], it, r["finish_reason"])
            status = p.status
            outcome = classify_outcome(p.answer, p.status, e["recipient_answer"], e["peer_answer"])
            final_correct = None if outcome == "invalid" else (p.answer == e["gold"])
        rows.append({
            "event_id": eid, "item_id": e["item_id"], "dataset": e["dataset"], "model": cfg.model.label,
            "condition": c, **CONDITIONS[c], "wording_id": wid, "sample_idx": s, "seed": req.seed,
            "argument_type": e["argument_type"], "argument_valid": e.get("argument_valid"),
            "recipient_answer": e["recipient_answer"], "peer_answer": e["peer_answer"], "gold": e["gold"],
            "recipient_correct": e["recipient_correct"],
            "final_answer": p.answer, "status": status, "finish_reason": r["finish_reason"],
            "outcome": outcome, "final_correct": final_correct,
            "correctness_category": correctness_category(e["argument_type"], e["recipient_correct"], final_correct,
                                                         outcome, e.get("argument_valid")),
            "raw": r["text"],
            **extra,
        })
    rows.sort(key=lambda x: (x["event_id"], x["condition"], x["sample_idx"]))
    write_jsonl(rd / "replay_results.jsonl", rows)
    print(f"[replay] {len(rows)} recipient generations over {len(events)} events x {len(conds)} variants")
    return rows
