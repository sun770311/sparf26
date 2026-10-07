"""Difficulty screening on separate samples: keep items with independent accuracy in [min_acc, max_acc]."""
from __future__ import annotations

import statistics

from . import prompts as P
from .backends import Backend, GenRequest, run_jobs
from .config import Config
from .data import Item, format_question, is_correct
from .io_utils import stable_seed, write_json, write_jsonl
from .parsing import parse_mc


def run_screening(items: list[Item], backend: Backend, cfg: Config) -> list[Item]:
    rd = cfg.path
    k = cfg.screen.samples_per_question
    roster = P.agent_names(cfg.trajectories.n_agents)
    reqs = []
    for it in items:
        msgs = [{"role": "system", "content": P.system_prompt(roster[0], roster)},
                {"role": "user", "content": P.initial_user(format_question(it))}]
        for s in range(k):
            reqs.append(GenRequest(f"screen|{it.item_id}|{s}", msgs,
                                   seed=stable_seed("screen", it.item_id, s, cfg.generation.seed)))
    res = run_jobs(backend, reqs, cfg.generation, rd / "screening_raw.jsonl", timing_path=rd / "timing.jsonl",
                   stage="screen")

    rows, selected = [], []
    for it in items:
        parsed = [parse_mc(res[f"screen|{it.item_id}|{s}"]["text"], it.labels,
                           res[f"screen|{it.item_id}|{s}"]["finish_reason"]) for s in range(k)]
        n_ok = sum(p.answer is not None for p in parsed)
        acc = sum(is_correct(it, p.answer) for p in parsed) / k  # unparseable counts as incorrect
        keep = cfg.screen.min_acc <= acc <= cfg.screen.max_acc
        rows.append({"item_id": it.item_id, "accuracy": acc, "parse_rate": n_ok / k, "keep": keep,
                     "answers": [p.answer for p in parsed]})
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
    write_json(rd / "screening_summary.json", summary)
    print("[screen]", summary)
    return selected
