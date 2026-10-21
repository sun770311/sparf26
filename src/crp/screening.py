"""Difficulty screening on separate samples: keep items with independent accuracy in [min_acc, max_acc]."""
from __future__ import annotations

import statistics

from . import prompts as P
from .backends import Backend, GenRequest, run_jobs
from .config import Config
from .data import Item, format_question, is_correct
from .io_utils import stable_seed, write_json, write_jsonl
from .parsing import parse_response


def run_screening(items: list[Item], backend: Backend, cfg: Config) -> list[Item]:
    rd = cfg.path
    k = cfg.screen.samples_per_question
    roster = P.agent_names(cfg.trajectories.n_agents)
    reqs = []
    for it in items:
        msgs = [{"role": "system", "content": P.system_prompt(roster[0], roster, it.dataset == "hotpotqa")},
                {"role": "user", "content": P.initial_user(format_question(it))}]
        for s in range(k):
            reqs.append(GenRequest(f"screen|{it.item_id}|{s}", msgs,
                                   seed=stable_seed("screen", it.item_id, s, cfg.generation.seed)))
    res = run_jobs(backend, reqs, cfg.generation, rd / "screening_raw.jsonl", timing_path=rd / "timing.jsonl",
                   stage="screen")

    parsed_by_id = {it.item_id: [parse_response(res[f"screen|{it.item_id}|{s}"]["text"], it,
        res[f"screen|{it.item_id}|{s}"]["finish_reason"]) for s in range(k)] for it in items}
    mappings = {}
    if cfg.data.name == "hotpotqa":
        from .hotpot import resolve_answers, write_item_review

        write_item_review(items, rd / "hotpot_item_review.csv")
        mappings = resolve_answers(items, {iid: [p.answer for p in ps] for iid, ps in parsed_by_id.items()},
                                   backend, cfg, "screen")
    rows, selected = [], []
    for it in items:
        parsed = parsed_by_id[it.item_id]
        extra = {}
        if it.dataset == "hotpotqa":
            from .hotpot import apply_resolution

            scored = [apply_resolution(it, p, mappings[it.item_id]) for p in parsed]
            unresolved = sum(p["correct"] is None for p in scored)
            acc = sum(p["correct"] is True for p in scored) / k
            extra = {"subset": it.meta["subset"], "n_ambiguous": unresolved,
                     "raw_answers": [p.answer for p in parsed], "answer_map": mappings[it.item_id],
                     "scored_responses": scored}
        else:
            unresolved = 0
            acc = sum(is_correct(it, p.answer) for p in parsed) / k
        n_ok = sum(p.answer is not None for p in parsed)
        keep = unresolved == 0 and cfg.screen.min_acc <= acc <= cfg.screen.max_acc
        rows.append({"item_id": it.item_id, "accuracy": acc, "parse_rate": n_ok / k, "keep": keep,
                     "answers": [p["answer"] for p in scored] if it.dataset == "hotpotqa" else [p.answer for p in parsed],
                     **extra})
        if keep:
            selected.append(it)
    write_jsonl(rd / "screening.jsonl", rows)
    write_jsonl(rd / "selected_items.jsonl", [it.to_dict() for it in selected])
    accs = [r["accuracy"] for r in rows]
    summary = {
        "n_screened": len(items), "n_selected": len(selected), "samples_per_question": k,
        "mean_accuracy": statistics.mean(accs) if accs else None,
        "n_ceiling(>max)": sum(a > cfg.screen.max_acc for a in accs),
        "n_floor(<min)": sum(a < cfg.screen.min_acc for a in accs),
        "parse_rate": statistics.mean(r["parse_rate"] for r in rows) if rows else None,
    }
    if cfg.data.name == "hotpotqa":
        summary["n_ambiguous_responses"] = sum(r["n_ambiguous"] for r in rows)
        summary["by_subset"] = {subset: {
            "n_screened": sum(r["subset"] == subset for r in rows),
            "n_selected": sum(r["subset"] == subset and r["keep"] for r in rows),
            "mean_accuracy": statistics.mean(r["accuracy"] for r in rows if r["subset"] == subset),
        } for subset in sorted({r["subset"] for r in rows})}
    write_json(rd / "screening_summary.json", summary)
    print("[screen]", summary)
    return selected
