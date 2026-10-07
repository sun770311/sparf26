"""Disagreement-event identification and eligibility.

Eligibility (pilot = round-0 events, before the recipient's answer was disclosed):
  E1 recipient has an identifiable initial answer (parse status ok)
  E2 a peer proposes a DIFFERENT answer (parse status ok) ...
  E3 ... with substantive reasoning (>= min words, not a bare restatement)
  E4 the interaction state is reconstructable (round-0 checkpoint exists)
  E5 coherent private/public versions are possible: the peer rationale does not reference other agents
     or prior interaction (it was produced independently, so it must not presuppose disclosure)
Selection is blind to what the recipient does next: only round-0 information is used, pair order is
randomized with a per-item seed, and the first eligible pair(s) are taken.
"""
from __future__ import annotations

import csv
import random
import re
from pathlib import Path

from .config import Config
from .data import Item, format_question
from .io_utils import read_jsonl, stable_seed, write_json, write_jsonl
from .parsing import word_count

INTERACTION_REF = re.compile(
    r"\b(agents?|other (?:agents|participants|models)|my (?:previous|earlier|initial|original) answer|"
    r"you (?:said|chose|answered|proposed|suggested)|your (?:answer|previous|earlier|initial|original))\b",
    re.IGNORECASE,
)


def argument_type(recipient_correct: bool, peer_correct: bool) -> str:
    if peer_correct and not recipient_correct:
        return "useful_correction"
    if recipient_correct and not peer_correct:
        return "misleading"
    return "both_incorrect"


def check_pair(rec: dict, peer: dict, min_words: int) -> list[str]:
    fails = []
    if rec["status"] != "ok" or rec["answer"] is None:
        fails.append("E1_recipient_unparsed")
    if peer["status"] != "ok" or peer["answer"] is None:
        fails.append("E2_peer_unparsed")
    elif rec["answer"] == peer["answer"]:
        fails.append("E2_no_disagreement")
    rationale = peer.get("rationale", "")
    if word_count(rationale) < min_words:
        fails.append("E3_rationale_too_short")
    elif re.fullmatch(r"(?i)\W*(?:the )?(?:answer|option)\W*(?:is)?\W*[A-E]\W*", rationale):
        fails.append("E3_rationale_restates_answer")
    if INTERACTION_REF.search(rationale):
        fails.append("E5_peer_references_interaction")
    return fails


def select_events(trajectories: list[dict], cfg: Config) -> list[dict]:
    rd, ec = cfg.path, cfg.events
    events, rejections = [], {}
    for t in trajectories:
        item = Item.from_dict(t["item"])
        if "0" not in t["snapshots"]:
            rejections["E4_no_checkpoint"] = rejections.get("E4_no_checkpoint", 0) + 1
            continue
        r0 = t["rounds"][0]["agents"]
        names = list(r0.keys())
        pairs = [(a, b) for a in names for b in names if a != b]
        random.Random(stable_seed("pairs", item.item_id)).shuffle(pairs)
        taken = 0
        for rec_name, peer_name in pairs:
            if taken >= ec.max_events_per_question:
                break
            fails = check_pair(r0[rec_name], r0[peer_name], ec.min_rationale_words)
            for f in fails:
                rejections[f] = rejections.get(f, 0) + 1
            if fails:
                continue
            rec, peer = r0[rec_name], r0[peer_name]
            natural_next = None  # recorded for characterization only (never used for selection)
            if len(t["rounds"]) > 1:
                natural_next = t["rounds"][1]["agents"][rec_name]["answer"]
            events.append({
                "event_id": f"{item.item_id}|r0|{rec_name.replace(' ', '')}<-{peer_name.replace(' ', '')}",
                "item_id": item.item_id, "dataset": item.dataset, "round": 0,
                "question_block": format_question(item), "labels": item.labels, "gold": item.gold,
                "recipient": rec_name, "peer": peer_name, "agents": names,
                "recipient_answer": rec["answer"], "recipient_rationale": rec["rationale"],
                "recipient_correct": rec["correct"],
                "peer_answer": peer["answer"], "peer_rationale": peer["rationale"], "peer_correct": peer["correct"],
                "argument_type": argument_type(rec["correct"], peer["correct"]),
                "checkpoint": t["snapshots"]["0"],
                "natural_next_answer": natural_next,
            })
            taken += 1
    write_jsonl(rd / "events.jsonl", events)
    export_audit_sheet(events, rd / "events_audit.csv")
    summary = {
        "n_trajectories": len(trajectories), "n_events": len(events),
        "by_argument_type": {k: sum(e["argument_type"] == k for e in events)
                             for k in ["useful_correction", "misleading", "both_incorrect"]},
        "rejection_reasons(pair-level)": rejections,
    }
    write_json(rd / "events_summary.json", summary)
    print("[events]", summary)
    return events


AUDIT_COLS = ["event_id", "argument_type", "gold", "recipient_answer", "peer_answer", "question_block",
              "peer_rationale", "argument_valid", "exclude", "notes"]


def export_audit_sheet(events: list[dict], path: Path):
    """Manual audit: argument_valid (1/0) judges reasoning quality independently of answer correctness;
    exclude (1) removes an event (e.g. ambiguous item, leaked reference, incoherent counterfactual)."""
    if path.exists():
        print(f"[events] {path} exists; not overwriting your audit annotations.")
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=AUDIT_COLS)
        w.writeheader()
        for e in events:
            w.writerow({k: e.get(k, "") for k in AUDIT_COLS})


def _truthy(v: str) -> bool:
    return str(v).strip().lower() in {"1", "y", "yes", "true", "x"}


def load_events(run_dir: Path, require_audit: bool = False) -> list[dict]:
    events = read_jsonl(run_dir / "events.jsonl")
    audit_path = run_dir / "events_audit.csv"
    audit = {}
    if audit_path.exists():
        with open(audit_path, newline="", encoding="utf-8") as f:
            audit = {r["event_id"]: r for r in csv.DictReader(f)}
    kept = []
    for e in events:
        a = audit.get(e["event_id"], {})
        if require_audit and str(a.get("argument_valid", "")).strip() == "":
            raise SystemExit(f"Event {e['event_id']} has no audit decision in {audit_path} (require_audit=True)")
        if _truthy(a.get("exclude", "")):
            continue
        av = str(a.get("argument_valid", "")).strip()
        e["argument_valid"] = None if av == "" else _truthy(av)
        kept.append(e)
    return kept
