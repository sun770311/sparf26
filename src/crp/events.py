"""Disagreement-event identification and eligibility.

Eligibility (pilot = round-0 events, before the recipient's answer was disclosed):
  E1 recipient has an identifiable initial answer (parse status ok)
  E2 a peer proposes a DIFFERENT answer (parse status ok) ...
  E3 ... with substantive reasoning (>= min words, not a bare restatement)
  E4 the interaction state is reconstructable (round-0 checkpoint exists)
  E5 coherent private/public versions are possible: the peer rationale does not reference other agents
     or prior interaction (it was produced independently, so it must not presuppose disclosure)
  E6 (optional, events.recipient_modal_rule) the recipient's answer is one the model favors in the
     independent screening samples. This avoids selecting unusual initial answers, which re-asking alone
     tends to change back to the model's preferred answer.
Selection is blind to what the recipient does next: only round-0 information is used, pair order is
randomized with a per-item seed, and the first eligible pair(s) are taken.
"""
from __future__ import annotations

import csv
import random
import re
from collections import Counter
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


MODAL_RULES = ("off", "vs_peer", "plurality")


def load_screening_shares(run_dir: Path) -> dict[str, dict]:
    """item_id -> {"n": samples, "counts": Counter(answer)} from the independent screening generations."""
    out = {}
    for r in read_jsonl(run_dir / "screening.jsonl"):
        answers = r.get("raw_answers", r["answers"])
        out[r["item_id"]] = {"n": len(answers), "counts": Counter(a for a in answers if a)}
    return out


def check_modal(rec_answer: str, peer_answer: str, scr: dict | None, rule: str, min_share: float) -> tuple[list, dict]:
    if rule not in MODAL_RULES:
        raise ValueError(f"recipient_modal_rule must be one of {MODAL_RULES}, got {rule!r}")
    if rule == "off" and min_share <= 0:
        return [], {}  # rule disabled: selection uses E1-E5 only
    if scr is None or scr["n"] == 0 or not scr["counts"]:
        return ["E6_no_screening_data"], {}
    counts, n = scr["counts"], scr["n"]
    info = {"recipient_screen_share": counts[rec_answer] / n, "peer_screen_share": counts[peer_answer] / n,
            "screen_modal_answers": sorted(a for a, c in counts.items() if c == max(counts.values()))}
    fails = []
    if rule == "vs_peer" and counts[rec_answer] < counts[peer_answer]:
        fails.append("E6_recipient_less_frequent_than_peer")
    if rule == "plurality" and counts[rec_answer] < max(counts.values()):
        fails.append("E6_recipient_not_modal")
    if info["recipient_screen_share"] < min_share:
        fails.append("E6_recipient_share_below_min")
    return fails, info


def _select(trajectories: list[dict], ec, shares: dict) -> tuple[list[dict], dict]:
    """Pure selection logic shared by the real run and the dry-run preview."""
    events, rejections = [], {}
    for t in trajectories:
        item = Item.from_dict(t["item"])
        item_shares = shares.get(item.item_id)
        if item.dataset == "hotpotqa" and item_shares is not None:
            from .hotpot import answer_key

            mapping = t["answer_map"]
            if any(mapping.get(answer_key(a)) is None for a in item_shares["counts"]):
                rejections["E6_ambiguous_screening_equivalence(item-level)"] = rejections.get(
                    "E6_ambiguous_screening_equivalence(item-level)", 0) + 1
                continue
            counts = Counter()
            for answer, count in item_shares["counts"].items():
                canonical = mapping.get(answer_key(answer))
                if canonical is not None:
                    counts[canonical] += count
            item_shares = {"n": item_shares["n"], "counts": counts}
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
            info = {}
            if not fails:
                more, info = check_modal(r0[rec_name]["answer"], r0[peer_name]["answer"], item_shares,
                                         ec.recipient_modal_rule, ec.min_recipient_share)
                fails += more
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
                "recipient_answer": rec.get("raw_answer", rec["answer"]), "recipient_rationale": rec["rationale"],
                "recipient_correct": rec["correct"],
                "peer_answer": peer.get("raw_answer", peer["answer"]), "peer_rationale": peer["rationale"], "peer_correct": peer["correct"],
                "argument_type": argument_type(rec["correct"], peer["correct"]),
                **info,
                "checkpoint": t["snapshots"]["0"],
                "natural_next_answer": natural_next,
                **({"item": item.to_dict(), "subset": item.meta["subset"],
                    "peer_supporting_facts": peer["supporting_facts"],
                    "recipient_supporting_facts": rec["supporting_facts"]} if item.dataset == "hotpotqa" else {}),
            })
            taken += 1
    return events, rejections


def _by_type(events):
    return {k: sum(e["argument_type"] == k for e in events) for k in ["useful_correction", "misleading", "both_incorrect"]}


def select_events(trajectories: list[dict], cfg: Config) -> list[dict]:
    rd, ec = cfg.path, cfg.events
    shares = load_screening_shares(rd)
    if ec.recipient_modal_rule != "off" and not shares:
        raise SystemExit("recipient_modal_rule needs screening.jsonl in the run directory; run `crp screen` first.")
    excluded = excluded_hotpot_items(rd)
    events, rejections = _select([t for t in trajectories if t["item"]["item_id"] not in excluded], ec, shares)
    write_jsonl(rd / "events.jsonl", events)
    export_audit_sheet(events, rd / "events_audit.csv")
    summary = {
        "n_trajectories": len(trajectories), "n_events": len(events),
        "selection_rule": {"recipient_modal_rule": ec.recipient_modal_rule,
                           "min_recipient_share": ec.min_recipient_share},
        "by_argument_type": _by_type(events),
        "rejection_reasons(pair-level)": rejections,
        **({"items_excluded_by_review": sorted(excluded)} if cfg.data.name == "hotpotqa" else {}),
    }
    if cfg.data.name == "hotpotqa":
        from .hotpot import SUBSETS

        summary["by_subset"] = {s: _by_type([e for e in events if e["subset"] == s]) for s in SUBSETS}
    write_json(rd / "events_summary.json", summary)
    print("[events]", summary)
    return events


def preview_selection(trajectories: list[dict], cfg: Config) -> dict:
    """Dry run: compare selection rules on existing trajectories. Writes ONLY events_preview.json; never
    touches events.jsonl or the audit sheet, so a completed run stays reproducible."""
    import dataclasses

    rd = cfg.path
    shares = load_screening_shares(rd)
    if not shares:
        raise SystemExit("Preview needs screening.jsonl in the run directory.")
    current = {e["event_id"] for e in read_jsonl(rd / "events.jsonl")}
    excluded = set()
    audit = rd / "events_audit.csv"
    if audit.exists():
        with open(audit, newline="", encoding="utf-8") as f:
            excluded = {r["event_id"] for r in csv.DictReader(f) if _truthy(r.get("exclude", ""))}
    variants = [("off", 0.0), ("vs_peer", 0.0), ("plurality", 0.0), ("plurality", 0.5)]
    rows = []
    for rule, ms in variants:
        ec = dataclasses.replace(cfg.events, recipient_modal_rule=rule, min_recipient_share=ms)
        evs, rej = _select(trajectories, ec, shares)
        ids = {e["event_id"] for e in evs}
        rows.append({"rule": rule + (f", share>={ms}" if ms else ""), "n_events": len(evs),
                     "by_argument_type": _by_type(evs),
                     "already_replayed": len(ids & (current - excluded)),
                     "new_pairs_not_replayed": len(ids - current),
                     "events": sorted(ids)})
    out = {"n_trajectories": len(trajectories), "n_current_events": len(current),
           "n_current_excluded": len(excluded), "variants": rows,
           "note": "Selection uses only round-0 answers and the independent screening samples."}
    write_json(rd / "events_preview.json", out)
    print(f"\n[events preview] {len(trajectories)} trajectories; current events.jsonl has {len(current)} "
          f"({len(excluded)} excluded in audit). Nothing in the run was modified.\n")
    print(f"  {'rule':24s} {'events':>6s}  {'useful/misl/both':>16s}  {'already replayed':>16s}  {'new pairs':>9s}")
    for r in rows:
        bt = r["by_argument_type"]
        print(f"  {r['rule']:24s} {r['n_events']:6d}  "
              f"{bt['useful_correction']:>6d}/{bt['misleading']}/{bt['both_incorrect']:<6d}  "
              f"{r['already_replayed']:16d}  {r['new_pairs_not_replayed']:9d}")
    print(f"\n  Details: {rd / 'events_preview.json'}")
    return out


AUDIT_COLS = ["event_id", "argument_type", "gold", "recipient_answer", "peer_answer", "question_block",
              "peer_rationale", "argument_valid", "exclude", "notes"]


def export_audit_sheet(events: list[dict], path: Path):
    """Manual audit: argument_valid (1/0) judges reasoning quality independently of answer correctness;
    exclude (1) removes an event (e.g. ambiguous item, leaked reference, incoherent counterfactual)."""
    existing = {}
    if path.exists():
        with path.open(newline="", encoding="utf-8") as f:
            existing = {row["event_id"]: row for row in csv.DictReader(f)}
    rows = []
    annotations = {"argument_valid", "exclude", "notes"}
    for e in events:
        row = {k: str(e.get(k, "")) for k in AUDIT_COLS}
        old = existing.get(e["event_id"])
        if old and all(old.get(k, "") == row[k] for k in AUDIT_COLS if k not in annotations):
            row.update({k: old.get(k, "") for k in annotations})
        rows.append(row)
    if path.exists() and rows == list(existing.values()):
        return
    if path.exists():
        import shutil

        shutil.copy2(path, path.with_suffix(".bak.csv"))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=AUDIT_COLS)
        w.writeheader()
        w.writerows(rows)


def carry_audit(src: Path, dst: Path) -> tuple[int, int]:
    """Copy argument_valid / exclude / notes from another run's audit sheet for events with the same event_id
    (same question, recipient, and peer, hence identical content). Returns (carried, still_needed)."""
    with open(src, newline="", encoding="utf-8") as f:
        old = {r["event_id"]: r for r in csv.DictReader(f)}
    with open(dst, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    carried = 0
    for r in rows:
        o = old.get(r["event_id"])
        if o and any(str(o.get(k, "")).strip() for k in ("argument_valid", "exclude")):
            for k in ("argument_valid", "exclude", "notes"):
                r[k] = o.get(k, "")
            carried += 1
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=AUDIT_COLS)
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in AUDIT_COLS} for r in rows)
    return carried, len(rows) - carried


def _truthy(v: str) -> bool:
    return str(v).strip().lower() in {"1", "y", "yes", "true", "x"}


def excluded_hotpot_items(run_dir: Path) -> set[str]:
    path = run_dir / "hotpot_item_review.csv"
    if not path.exists():
        return set()
    with path.open(newline="", encoding="utf-8") as f:
        return {r["item_id"] for r in csv.DictReader(f) if _truthy(r.get("exclude", ""))}


def load_events(run_dir: Path, require_audit: bool = False) -> list[dict]:
    events = read_jsonl(run_dir / "events.jsonl")
    audit_path = run_dir / "events_audit.csv"
    audit = {}
    if audit_path.exists():
        with open(audit_path, newline="", encoding="utf-8") as f:
            audit = {r["event_id"]: r for r in csv.DictReader(f)}
    kept = []
    excluded = excluded_hotpot_items(run_dir)
    for e in events:
        if e["item_id"] in excluded:
            continue
        a = audit.get(e["event_id"], {})
        if require_audit and str(a.get("argument_valid", "")).strip() == "":
            raise SystemExit(f"Event {e['event_id']} has no audit decision in {audit_path} (require_audit=True)")
        if _truthy(a.get("exclude", "")):
            continue
        av = str(a.get("argument_valid", "")).strip()
        e["argument_valid"] = None if av == "" else _truthy(av)
        kept.append(e)
    return kept
