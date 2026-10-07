"""Command line entry point.

    crp screen        --config C   # difficulty screening -> selected_items.jsonl
    crp trajectories  --config C   # Stage 1 -> trajectories.jsonl (+ per-turn snapshots)
    crp events        --config C   # eligible disagreement events -> events.jsonl, events_audit.csv
    crp validate      --config C   # manipulation validation gate -> validation_report.json
    crp replay        --config C   # Stage 2+3 counterfactual replay -> replay_results.jsonl
    crp analyze       --config C   # Stage 4 -> analysis_report.md
    crp pilot         --config C   # all of the above in order
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time

from .config import Config
from .io_utils import read_jsonl, run_manifest, write_json, write_jsonl

STAGES = ["screen", "trajectories", "events", "validate", "replay", "analyze"]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="crp")
    ap.add_argument("command", choices=STAGES + ["pilot"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--strict", action="store_true", help="pilot: stop right after validate if the gate fails")
    ap.add_argument("--skip-gate", action="store_true",
                    help="replay: run even without a passing validation report (recorded in the manifest)")
    ap.add_argument("--require-audit", action="store_true", help="replay: require manual audit for every event")
    args = ap.parse_args(argv)

    cfg = Config.load(args.config)
    rd = cfg.path
    rd.mkdir(parents=True, exist_ok=True)
    shutil.copy(args.config, rd / "config.yaml")
    write_json(rd / f"manifest_{args.command}_{time.strftime('%Y%m%d-%H%M%S')}.json",
               {"command": args.command, "args": vars(args), "config": cfg.to_dict(), **run_manifest()})

    stages = STAGES if args.command == "pilot" else [args.command]
    backend = None

    def get_backend():
        nonlocal backend
        if backend is None:
            from .backends import make_backend

            backend = make_backend(cfg.model)
        return backend

    for stage in stages:
        print(f"\n=== {stage} ===")
        if stage == "screen":
            from .data import load_items
            from .screening import run_screening

            items, manifest = load_items(cfg.data)
            write_json(rd / "dataset_manifest.json", manifest)
            write_jsonl(rd / "screened_items.jsonl", [it.to_dict() for it in items])
            run_screening(items, get_backend(), cfg)
        elif stage == "trajectories":
            from .data import Item
            from .trajectories import run_trajectories

            items = [Item.from_dict(d) for d in read_jsonl(rd / "selected_items.jsonl")]
            if not items:
                sys.exit("No selected items; run `screen` first (or loosen screen thresholds).")
            run_trajectories(items, get_backend(), cfg)
        elif stage == "events":
            from .events import select_events

            select_events(read_jsonl(rd / "trajectories.jsonl"), cfg)
        elif stage == "validate":
            from .events import load_events
            from .validation import run_validation

            report = run_validation(load_events(rd), get_backend(), cfg)
            if args.command == "pilot" and args.strict and not report["pass"]:
                sys.exit("Validation gate failed (Early Stopping Point 1). Inspect validation_report.json and "
                         "manipulation_examples.md before replaying.")
        elif stage == "replay":
            from .events import load_events
            from .replay import run_replay

            events = load_events(rd, require_audit=args.require_audit)
            if not events:
                sys.exit("No eligible events.")
            if not args.skip_gate:
                check_gate(cfg, events)
            run_replay(events, get_backend(), cfg)
        elif stage == "analyze":
            from .analysis import analyze

            analyze(cfg)


def check_gate(cfg, events):
    """Replay only after a validation report that passed AND whose inputs are all unchanged: prompt templates,
    model/provider, generation settings, validation thresholds, human review file, and each event's content."""
    from .io_utils import read_json
    from .validation import gate_inputs

    path = cfg.path / "validation_report.json"
    if not path.exists():
        sys.exit("Validation gate: no validation_report.json. Run `crp validate` first.")
    rep = read_json(path)
    if not rep.get("pass"):
        failed = [g for g in rep.get("gates", []) if not rep.get(g, {}).get("pass")]
        sys.exit(f"Validation gate: last validation FAILED ({', '.join(failed) or 'see report'}). "
                 "Fix and rerun `crp validate` (or pass --skip-gate, which is recorded).")
    old, now = rep.get("gate_inputs") or {}, gate_inputs(cfg, events)
    changed = [k for k in ("templates", "model", "generation", "validation_config", "review_file")
               if old.get(k) != now[k]]
    validated = old.get("events", {})
    missing = [e for e in now["events"] if e not in validated]
    altered = [e for e, h in now["events"].items() if e in validated and validated[e] != h]
    if changed or missing or altered:
        parts = ([f"changed since validation: {', '.join(changed)}"] if changed else []) + \
                ([f"{len(missing)} events not validated (e.g. {missing[0]})"] if missing else []) + \
                ([f"{len(altered)} events changed content (e.g. {altered[0]})"] if altered else [])
        sys.exit("Validation gate: " + "; ".join(parts) + ". Rerun `crp validate` (cached calls are reused).")
    print("[gate] validation passed and all validated inputs are unchanged")


if __name__ == "__main__":
    main()
