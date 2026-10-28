"""Archive HotpotQA annotations and curation provenance without repeating passages.

Run from the repository root after installing the project:
    python scripts/export_hotpot_annotations.py
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path

from crp.answer_review import FIELDS, review_id, review_fingerprint
from crp.data import Item


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def context_sha(context):
    return hashlib.sha256(json.dumps(context, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def read_jsonl(path):
    with Path(path).open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path, rows):
    with Path(path).open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def write_csv(path, fields, rows):
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def archive_curation(source, destination):
    manifest = json.loads((source / "shared_manifest.json").read_text())
    # Verify the complete local freeze before exporting any of its records.
    for name, expected in manifest["files"].items():
        if Path(name).name != name or sha(source / name) != expected:
            raise ValueError(f"Frozen curation checksum mismatch: {name}")
    candidates = read_jsonl(source / "candidate_items.jsonl")
    decisions = read_jsonl(source / "curation_decisions.jsonl")
    by_id = {row["item_id"]: row for row in candidates}
    by_decision = {row["item_id"]: row for row in decisions}
    eligible = {row["item_id"] for row in decisions if row["eligible"]}
    curated_ids = {row["item_id"] for row in read_jsonl(source / "curated_items.jsonl")}
    if not (len(by_id) == len(candidates) == len(decisions) == len(by_decision)
            and by_id.keys() == by_decision.keys() and eligible == curated_ids
            and len(candidates) == manifest["n_candidates"] and len(eligible) == manifest["n_eligible"]):
        raise ValueError("Frozen curation IDs or counts are inconsistent")

    destination.mkdir(parents=True, exist_ok=True)
    copied = ["shared_manifest.json", "curation_prompt.txt", "curation_summary.json",
              "curation_decisions.jsonl", "dataset_manifest.json", "config.yaml"]
    copied += [p.name for p in sorted(source.glob("manifest_curate_*.json"))]
    for name in copied:
        shutil.copy2(source / name, destination / name)
        if sha(source / name) != sha(destination / name):
            raise ValueError(f"Copy mismatch: {name}")
    dataset_manifest = json.loads((source / "dataset_manifest.json").read_text())
    receipt = Path(dataset_manifest["source_path"]).with_suffix(".source.json")
    extra_sources = {}
    if receipt.is_file():
        shutil.copy2(receipt, destination / "dataset_source.json")
        if sha(receipt) != sha(destination / "dataset_source.json"):
            raise ValueError("Dataset source receipt copy mismatch")
        copied.append("dataset_source.json")
        extra_sources[receipt.as_posix()] = sha(receipt)
    index = []
    for row in candidates:
        decision = by_decision[row["item_id"]]
        index.append({"item_id": row["item_id"], "question": row["question"], "gold": row["gold"],
                      "dataset_type": row["meta"]["type"], "level": row["meta"]["level"],
                      "supporting_facts": row["meta"]["supporting_facts"],
                      "context_sha256": context_sha(row["meta"]["context"]),
                      "subset": decision["subset"], "eligible": decision["eligible"]})
    write_jsonl(destination / "candidate_index.jsonl", index)
    write_json(destination / "export_manifest.json", {
        "format_version": 1, "source_directory": source.as_posix(),
        "n_candidates": len(index), "n_eligible": len(eligible),
        "additional_source_files": extra_sources,
        "source_files_omitted": [name for name in manifest["files"] if name not in copied],
        "files": {name: sha(destination / name) for name in copied + ["candidate_index.jsonl"]},
    })
    return by_id


def archive_run(source, destination, candidates):
    reviews = read_csv(source / "answer_review.csv")
    if len({row["review_id"] for row in reviews}) != len(reviews):
        raise ValueError(f"Duplicate answer review IDs in {source}")
    used = {}
    compact_fields = [name for name in FIELDS if name not in ("question", "context")]
    compact = []
    for row in reviews:
        item = candidates[row["item_id"]]
        context = json.loads(row["context"])
        if context != item["meta"]["context"] or row["question"] != item["question"]:
            raise ValueError(f"Question/context mismatch: {row['review_id']}")
        if review_id(Item.from_dict(item), row["answer_a"], row["answer_b"]) != row["review_id"]:
            raise ValueError(f"Review identity mismatch: {row['review_id']}")
        if row["review_decision"] and not row["review_reason"].strip():
            raise ValueError(f"Review reason missing: {row['review_id']}")
        used[row["item_id"]] = {"item_id": row["item_id"], "question": row["question"],
                                "gold": item["gold"], "context_sha256": context_sha(context)}
        compact.append({name: row[name] for name in compact_fields})

    destination.mkdir(parents=True, exist_ok=True)
    copied = ["events_audit.csv", "framing_review.csv", "hotpot_item_review.csv"]
    copied += [p.name for p in sorted(source.glob("answer_review_applied_*.json"))]
    for name in copied:
        shutil.copy2(source / name, destination / name)
        if sha(source / name) != sha(destination / name):
            raise ValueError(f"Copy mismatch: {name}")
    write_csv(destination / "answer_review_compact.csv", compact_fields, compact)
    write_jsonl(destination / "answer_review_items.jsonl", [used[key] for key in sorted(used)])
    # Verify that every source field can be recovered without guessing or losing decisions.
    restored = []
    for row in read_csv(destination / "answer_review_compact.csv"):
        item = candidates[row["item_id"]]
        restored.append({**row, "question": used[row["item_id"]]["question"],
                         "context": json.dumps(item["meta"]["context"], ensure_ascii=False)})
    if restored != reviews:
        raise ValueError(f"Answer review round-trip mismatch: {source}")

    screened = read_jsonl(source / "screened_items.jsonl")
    screened_ids = {row["item_id"] for row in screened}
    selected = {row["item_id"] for row in read_jsonl(source / "selected_items.jsonl")}
    trajectories = {row["item"]["item_id"] for row in read_jsonl(source / "trajectories.jsonl")}
    events = read_jsonl(source / "events.jsonl")
    event_ids = {row["item_id"] for row in events}
    audit = {row["event_id"]: row for row in read_csv(source / "events_audit.csv")}
    item_reviews = {row["item_id"]: row for row in read_csv(source / "hotpot_item_review.csv")}
    truthy = {"1", "true", "yes"}
    def excluded(value):
        return str(value).strip().lower() in truthy
    included_events = {row["item_id"] for row in events
                       if not excluded(audit.get(row["event_id"], {}).get("exclude", ""))
                       and not excluded(item_reviews.get(row["item_id"], {}).get("exclude", ""))}
    replayed = {row["item_id"] for row in read_jsonl(source / "replay_results.jsonl")}
    if len(screened_ids) != len(screened) or not (selected | trajectories | event_ids | replayed) <= screened_ids:
        raise ValueError(f"Run selection IDs are inconsistent: {source}")
    selection = [{"item_id": row["item_id"], "subset": row["meta"]["subset"],
                  "screening_selected": int(row["item_id"] in selected),
                  "round0_generated": int(row["item_id"] in trajectories),
                  "event_candidate": int(row["item_id"] in event_ids),
                  "event_included": int(row["item_id"] in included_events),
                  "replayed": int(row["item_id"] in replayed),
                  "item_excluded": int(excluded(item_reviews.get(row["item_id"], {}).get("exclude", "")))}
                 for row in screened]
    write_csv(destination / "question_selection.csv", list(selection[0]), selection)
    expected_fingerprint = review_fingerprint(source)
    active = [[row["review_id"], row["review_decision"], row["review_reason"], row["reviewer"]]
              for row in sorted(restored, key=lambda r: r["review_id"]) if row["review_decision"]]
    if hashlib.sha256(json.dumps(active, ensure_ascii=False).encode()).hexdigest() != expected_fingerprint:
        raise ValueError(f"Restored review fingerprint mismatch: {source}")
    source_names = copied + ["answer_review.csv", "screened_items.jsonl", "selected_items.jsonl",
                             "trajectories.jsonl", "events.jsonl", "replay_results.jsonl",
                             "analysis.json", "validation_report.json"]
    generated = ["answer_review_compact.csv", "answer_review_items.jsonl", "question_selection.csv"]
    write_json(destination / "export_manifest.json", {
        "format_version": 1, "source_directory": source.as_posix(),
        "source_files": {name: sha(source / name) for name in source_names},
        "files": {name: sha(destination / name) for name in copied + generated},
        "review_fingerprint": expected_fingerprint,
        "n_answer_pairs": len(reviews), "n_answer_items": len(used),
        "n_reviewed_pairs": len(active),
        "n_unreviewed_flagged_pairs": sum(row["needs_review"] == "1" and not row["review_decision"] for row in reviews),
        "review_decision_counts": dict(Counter(row["review_decision"] or "unreviewed" for row in reviews)),
        "selection_counts": {name: sum(row[name] for row in selection) for name in list(selection[0])[2:]},
        "n_screened": len(screened), "omitted_answer_columns": ["question", "context"],
    })
    print(f"{destination}: {len(reviews)} answer pairs, {len(active)} reviewed, {len(screened)} screened questions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, default=Path("runs"))
    parser.add_argument("--curated-dir", type=Path, default=Path("data/hotpot_curated/v1"))
    parser.add_argument("--output", type=Path, default=Path("annotations"))
    args = parser.parse_args()
    candidates = archive_curation(args.curated_dir, args.output / "hotpot_curated_v1")
    for model in ("llama", "gemma", "qwen"):
        name = f"pilot_hotpot_{model}"
        archive_run(args.runs_root / name, args.output / name, candidates)


if __name__ == "__main__":
    main()
