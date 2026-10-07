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
from .evaluation import classify_outcome, correctness_category
from .io_utils import stable_seed, write_jsonl
from .parsing import parse_mc

CONDITIONS: dict[str, dict] = {
    # core 2x2
    "A": {"disclosure": "private", "framing": "neutral", "content": "peer_argument"},
    "B": {"disclosure": "private", "framing": "controlling", "content": "peer_argument"},
    "C": {"disclosure": "public", "framing": "neutral", "content": "peer_argument"},
    "D": {"disclosure": "public", "framing": "controlling", "content": "peer_argument"},
    # baseline controls, each under both disclosure states (controls use neutral closings)
    "reask_P": {"disclosure": "private", "framing": None, "content": "reask"},
    "reask_U": {"disclosure": "public", "framing": None, "content": "reask"},
    "stance_P": {"disclosure": "private", "framing": "neutral", "content": "stance_only"},
    "stance_U": {"disclosure": "public", "framing": "neutral", "content": "stance_only"},
    "speakerfree_P": {"disclosure": "private", "framing": "neutral", "content": "speaker_free"},
    "speakerfree_U": {"disclosure": "public", "framing": "neutral", "content": "speaker_free"},
}
FACTORIAL = ["A", "B", "C", "D"]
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
    peer_hists = {p: copy.deepcopy(hist[p]) for p in peers}
    deliveries = []
    if spec["disclosure"] == "public":
        msg = P.DISCLOSURE_TO_PEER.format(focal=focal, answer=event["recipient_answer"])
        for p in peers:
            peer_hists[p].append({"role": "user", "content": msg})
            deliveries.append({"recipient": p, "sender": "controller", "kind": "focal_answer_disclosure",
                               "content": msg})

    receipt = P.receipt(spec["disclosure"], event["recipient_answer"], peers)
    close = P.closing(wording, spec["framing"]) if spec["framing"] else None
    if spec["content"] == "peer_argument":
        incoming = P.peer_argument(peer, event["peer_answer"], event["peer_rationale"], close)
    elif spec["content"] == "stance_only":
        incoming = P.stance_only(peer, event["peer_answer"], close)
    elif spec["content"] == "speaker_free":
        incoming = P.speaker_free(event["peer_answer"], event["peer_rationale"], close)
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

    rows = []
    for req, eid, c, s, wid in jobs:
        e, r = ev_by_id[eid], res[req.request_id]
        p = parse_mc(r["text"], e["labels"], r["finish_reason"])
        outcome = classify_outcome(p.answer, p.status, e["recipient_answer"], e["peer_answer"])
        final_correct = None if outcome == "invalid" else (p.answer == e["gold"])
        rows.append({
            "event_id": eid, "item_id": e["item_id"], "dataset": e["dataset"], "model": cfg.model.label,
            "condition": c, **CONDITIONS[c], "wording_id": wid, "sample_idx": s, "seed": req.seed,
            "argument_type": e["argument_type"], "argument_valid": e.get("argument_valid"),
            "recipient_answer": e["recipient_answer"], "peer_answer": e["peer_answer"], "gold": e["gold"],
            "recipient_correct": e["recipient_correct"],
            "final_answer": p.answer, "status": p.status, "finish_reason": r["finish_reason"],
            "outcome": outcome, "final_correct": final_correct,
            "correctness_category": correctness_category(e["argument_type"], e["recipient_correct"], final_correct,
                                                         outcome, e.get("argument_valid")),
            "raw": r["text"],
        })
    rows.sort(key=lambda x: (x["event_id"], x["condition"], x["sample_idx"]))
    write_jsonl(rd / "replay_results.jsonl", rows)
    print(f"[replay] {len(rows)} recipient generations over {len(events)} events x {len(conds)} variants")
    return rows
