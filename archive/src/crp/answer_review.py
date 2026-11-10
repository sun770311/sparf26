"""Context-bound, auditable overrides for HotpotQA answer-equivalence decisions."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from .data import Item
from .io_utils import read_jsonl

FIELDS = ["review_id", "item_id", "question", "context", "answer_a", "answer_b", "judge_decision",
          "judge_reason", "effective_decision", "needs_review", "stages", "review_decision", "review_reason", "reviewer"]
EDITABLE = ("review_decision", "review_reason", "reviewer")
DECISIONS = {"SAME", "DIFFERENT", "UNCERTAIN"}


def review_id(item, a, b):
    from .hotpot import answer_key

    payload = [item.item_id, item.question, item.meta["context"], item.gold, sorted([answer_key(a), answer_key(b)])]
    return hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def read_reviews(path):
    if not Path(path).exists():
        return {}
    with Path(path).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for row in rows:
        key = row.get("review_id", "")
        if not key or key in out:
            raise ValueError("Answer review sheet contains missing or duplicate review_id values")
        decision = row.get("review_decision", "").strip().upper()
        if decision and (decision not in DECISIONS or not row.get("review_reason", "").strip()):
            raise ValueError(f"Review {key}: use SAME, DIFFERENT, or UNCERTAIN and provide review_reason")
        row["review_decision"] = decision
        out[key] = row
    return out


def review_fingerprint(run_dir):
    rows = read_reviews(Path(run_dir) / "answer_review.csv")
    active = [[key, *(row.get(k, "") for k in EDITABLE)] for key, row in sorted(rows.items()) if row["review_decision"]]
    return hashlib.sha256(json.dumps(active, ensure_ascii=False).encode()).hexdigest()


def apply_reviews(items, audit, path, stage):
    """Keep model decisions intact and add the effective reviewed decision separately."""
    previous = read_reviews(path)
    by_id = {it.item_id: it for it in items}
    for row in audit:
        key = review_id(by_id[row["item_id"]], row["answer_a"], row["answer_b"])
        old = previous.get(key, {})
        decision = old.get("review_decision", "")
        if decision and (old.get("item_id") != row["item_id"] or review_id(
            by_id[row["item_id"]], old.get("answer_a", ""), old.get("answer_b", "")) != key):
            raise ValueError(f"Review {key}: identity columns were changed; edit only review_decision, review_reason, reviewer")
        if decision and (old.get("question") != by_id[row["item_id"]].question or
                         old.get("context") != json.dumps(by_id[row["item_id"]].meta["context"], ensure_ascii=False)):
            raise ValueError(f"Review {key}: question/context columns were changed; regenerate the sheet")
        row.update({"review_id": key, "judge_decision": row.get("judge_decision", row["decision"]),
            "effective_decision": decision or row["decision"], "decision_source": "review" if decision else "judge",
            "review_reason": old.get("review_reason", "") if decision else "",
            "reviewer": old.get("reviewer", "") if decision else "", "stage": stage})
    return audit


def write_reviews(items, audit, path, stage, mappings):
    from .hotpot import answer_key

    path = Path(path)
    rows = read_reviews(path)
    by_id = {it.item_id: it for it in items}
    for result in audit:
        item = by_id[result["item_id"]]
        key = result["review_id"]
        old = rows.get(key, {})
        unresolved = any(mappings[item.item_id].get(answer_key(result[k])) is None for k in ("answer_a", "answer_b"))
        stages = sorted(set(filter(None, old.get("stages", "").split(","))) | {stage})
        rows[key] = {"review_id": key, "item_id": item.item_id, "question": item.question,
            "context": json.dumps(item.meta["context"], ensure_ascii=False),
            "answer_a": result["answer_a"], "answer_b": result["answer_b"],
            "judge_decision": result["judge_decision"], "judge_reason": result["reason"],
            "effective_decision": result["effective_decision"], "needs_review": "1" if unresolved else "0",
            "stages": ",".join(stages), **{k: old.get(k, "") for k in EDITABLE}}
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp.csv")
    with temp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows[key] for key in sorted(rows))
    temp.replace(path)


def export_existing_reviews(cfg):
    """Export saved judgments only; never call an inference backend."""
    from .hotpot import cluster_answers, answer_key

    items = {r["item_id"]: Item.from_dict(r) for r in read_jsonl(cfg.path / "screened_items.jsonl")}
    for row in read_jsonl(cfg.path / "trajectories.jsonl"):
        items[row["item"]["item_id"]] = Item.from_dict(row["item"])
    for row in read_jsonl(cfg.path / "events.jsonl"):
        if "item" in row:
            items[row["item_id"]] = Item.from_dict(row["item"])
    total = 0
    for path in sorted(cfg.path.glob("answer_judgments_*.jsonl")):
        stage = path.stem.removeprefix("answer_judgments_")
        audit = read_jsonl(path)
        used = {r["item_id"] for r in audit}
        if not used <= items.keys():
            raise ValueError(f"Missing question/context for {path}")
        active = [items[iid] for iid in sorted(used)]
        apply_reviews(active, audit, cfg.path / "answer_review.csv", stage)
        mappings = {}
        for item in active:
            pairs = [r for r in audit if r["item_id"] == item.item_id]
            answers = [r[k] for r in pairs for k in ("answer_a", "answer_b")]
            decisions = {tuple(sorted((answer_key(r["answer_a"]), answer_key(r["answer_b"])))):
                r["effective_decision"] for r in pairs}
            mappings[item.item_id] = cluster_answers(answers, item.gold, decisions)
        write_reviews(active, audit, cfg.path / "answer_review.csv", stage, mappings)
        total += len(audit)
    print(f"[review-answers] {total} saved pairs exported; no model calls. " +
          ("Edit answer_review.csv, then run rescore." if total else "No judgments yet; rerun after answer judging finishes."))
