"""Freeze and reuse complete HotpotQA curation without calling a model."""
from __future__ import annotations

import hashlib
import json
import random
import shutil
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from .backends import GenRequest, cache_key
from .config import Config
from .data import Item, format_question
from .hotpot import SUBSETS, judge_generation
from .hotpot_curation import CURATION_SYSTEM
from .io_utils import read_json, read_jsonl, stable_seed, write_json, write_jsonl


FILES = ("candidate_items.jsonl", "curated_items.jsonl", "curation_decisions.jsonl", "curation_raw.jsonl",
         "curation_summary.json", "dataset_manifest.json", "config.yaml")


def checksum(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def item_hash(item):
    return hashlib.sha256(json.dumps(item.to_dict(), sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def judge_identity(cfg):
    model = cfg.answer_judge.model
    if not model:
        raise ValueError("Shared curation requires an explicitly configured fixed judge")
    return {"backend": model.get("backend", "openai"), "model_id": model["model_id"],
            "base_url": model.get("base_url"), "extra_body": model.get("extra_body")}


def freeze_curation(source, destination):
    """Export only a complete full-pool curation; never overwrite an existing version."""
    source, destination = Path(source), Path(destination)
    if destination.exists():
        raise ValueError(f"{destination} already exists; choose a new version directory")
    for name in FILES:
        if not (source / name).is_file():
            raise ValueError(f"Missing curation artifact: {source / name}")
    cfg = Config.load(source / "config.yaml")
    candidates = [Item.from_dict(row) for row in read_jsonl(source / "candidate_items.jsonl")]
    decisions = read_jsonl(source / "curation_decisions.jsonl")
    curated = read_jsonl(source / "curated_items.jsonl")
    summary = read_json(source / "curation_summary.json")
    ids = {it.item_id for it in candidates}
    if len(ids) != len(candidates) or {r["item_id"] for r in decisions} != ids or len(decisions) != len(ids):
        raise ValueError("Candidate and decision IDs must be unique and complete")
    eligible = {r["item_id"] for r in decisions if r["eligible"]}
    if {r["item_id"] for r in curated} != eligible or len(curated) != len(eligible):
        raise ValueError("Freeze requires all eligible items, before per-group subsampling")
    if (summary["n_candidates"], summary["n_eligible"], summary["n_selected"]) != (len(ids), len(eligible), len(eligible)):
        raise ValueError("Curation summary counts do not match artifacts")
    gen = judge_generation(cfg)
    if summary["judge"] != judge_identity(cfg) or summary["judge_generation"] != asdict(gen):
        raise ValueError("Judge provenance does not match the resolved source configuration")
    # Verify each decision has a successful cached response for this precise prompt/model/seed.
    keys = {r.get("cache_key") for r in read_jsonl(source / "curation_raw.jsonl") if not r.get("error")}
    for item in candidates:
        rid = f"curate|{item.item_id}"
        annotations = {"proposed_gold_answer": item.gold, "annotated_supporting_facts": item.meta["supporting_facts"]}
        req = GenRequest(rid, [{"role": "system", "content": CURATION_SYSTEM},
            {"role": "user", "content": format_question(item) + "\n\nAnnotations to audit:\n" + json.dumps(annotations)}],
            seed=stable_seed(rid, cfg.answer_judge.seed))
        if cache_key(req, gen, summary["judge"]) not in keys:
            raise ValueError(f"Missing matching successful curation response for {item.item_id}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = destination.with_name(destination.name + ".staging")
    if staging.exists():
        raise ValueError(f"Unfinished export exists at {staging}; inspect it before retrying")
    staging.mkdir()
    for name in FILES:
        shutil.copy2(source / name, staging / name)
    (staging / "curation_prompt.txt").write_text(CURATION_SYSTEM, encoding="utf-8")
    for path in sorted(source.glob("manifest_curate_*.json")):
        shutil.copy2(path, staging / path.name)
    manifest = {"format_version": 1, "source_run": str(source.resolve()), "n_candidates": len(ids),
        "n_eligible": len(eligible), "judge": summary["judge"], "judge_generation": summary["judge_generation"],
        "n_available_by_subset": summary["n_available_by_subset"],
        "files": {p.name: checksum(p) for p in staging.iterdir() if p.is_file()}}
    write_json(staging / "shared_manifest.json", manifest)
    staging.rename(destination)
    return manifest


def load_shared_curation(items, cfg):
    path = Path(cfg.data.curated_dir)
    manifest = read_json(path / "shared_manifest.json")
    if manifest.get("format_version") != 1:
        raise ValueError("Unsupported shared HotpotQA curation format")
    for name, expected in manifest["files"].items():
        if Path(name).name != name or checksum(path / name) != expected:
            raise ValueError(f"Shared curation checksum mismatch: {name}")
    if manifest["judge"] != judge_identity(cfg) or manifest["judge_generation"] != asdict(judge_generation(cfg)):
        raise ValueError("Configured fixed judge differs from the shared curation judge; choose a matching version")
    frozen = {r["item_id"]: Item.from_dict(r) for r in read_jsonl(path / "candidate_items.jsonl")}
    for item in items:
        if item.item_id not in frozen or item_hash(item) != item_hash(frozen[item.item_id]):
            raise ValueError(f"Shared curation does not match dataset item {item.item_id}")
    ids = {it.item_id for it in items}
    buckets = {s: [] for s in SUBSETS}
    for row in read_jsonl(path / "curated_items.jsonl"):
        if row["item_id"] in ids:
            it = Item.from_dict(row)
            buckets[it.meta["subset"]].append(it)
    limit = cfg.data.per_subset
    if limit is not None and limit < 1:
        raise ValueError("data.per_subset must be positive or null")
    selected = []
    for subset, candidates in buckets.items():
        selected.extend(candidates if limit is None else random.Random(stable_seed(cfg.data.seed, subset)).sample(
            candidates, min(limit, len(candidates))))
    selected.sort(key=lambda it: it.item_id)
    summary = {**read_json(path / "curation_summary.json"), "n_candidates": len(items),
        "n_eligible": sum(map(len, buckets.values())), "n_selected": len(selected),
        "n_available_by_subset": {s: len(v) for s, v in buckets.items()},
        "n_selected_by_subset": {s: sum(it.meta["subset"] == s for it in selected) for s in SUBSETS},
        "shared_source": str(path.resolve()), "shared_manifest_sha256": checksum(path / "shared_manifest.json")}
    decisions = [r for r in read_jsonl(path / "curation_decisions.jsonl") if r["item_id"] in ids]
    summary["decision_status"] = dict(Counter(d["status"] for d in decisions))
    summary["rejection_flags"] = {k: sum(d[k] is not True for d in decisions)
        for k in ("gold_supported", "unambiguous", "requires_both_paragraphs")}
    # Per-run views leave the frozen directory untouched. Raw responses stay centralized.
    write_jsonl(cfg.path / "curated_items.jsonl", [it.to_dict() for it in selected])
    write_jsonl(cfg.path / "curation_decisions.jsonl", decisions)
    write_json(cfg.path / "curation_summary.json", summary)
    print(f"[curate] reused shared curation: {len(selected)} questions; 0 model calls ({path})")
    return selected, summary
