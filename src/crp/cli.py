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

# Files reused by init-from: screening and trajectories (the expensive, model-specific stages) plus raw
# caches, so unchanged prompts are not regenerated, and the human framing ratings (carried over by text match).
INIT_FROM_FILES = ["dataset_manifest.json", "screened_items.jsonl", "selected_items.jsonl", "screening.jsonl",
                   "screening_raw.jsonl", "screening_summary.json", "trajectories.jsonl", "trajectories_raw.jsonl",
                   "trajectory_summary.json", "replay_raw.jsonl", "validation_raw.jsonl", "framing_review.csv"]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="crp")
    ap.add_argument("command", choices=STAGES + ["pilot", "init-from"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--strict", action="store_true", help="pilot: stop right after validate if the gate fails")
    ap.add_argument("--skip-gate", action="store_true",
                    help="replay: run even without a passing validation report (recorded in the manifest)")
    ap.add_argument("--source", help="init-from: run directory to reuse screening and trajectories from")
    ap.add_argument("--carry-audit", help="events: copy audit decisions for matching event_ids from this CSV")
    ap.add_argument("--dry-run", action="store_true",
                    help="events: preview selection rules on existing trajectories without writing events.jsonl")
    ap.add_argument("--require-audit", action="store_true", help="replay: require manual audit for every event")
    args = ap.parse_args(argv)

    cfg = Config.load(args.config)
    rd = cfg.path
    rd.mkdir(parents=True, exist_ok=True)
    shutil.copy(args.config, rd / "config.yaml")
    write_json(rd / f"manifest_{args.command}_{time.strftime('%Y%m%d-%H%M%S')}.json",
               {"command": args.command, "args": vars(args), "config": cfg.to_dict(), **run_manifest()})

    if args.command == "init-from":
        init_from(cfg, args.source)
        return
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
            from .events import preview_selection, select_events

            if args.dry_run:
                preview_selection(read_jsonl(rd / "trajectories.jsonl"), cfg)
            else:
                select_events(read_jsonl(rd / "trajectories.jsonl"), cfg)
                if args.carry_audit:
                    from pathlib import Path
                    from .events import carry_audit

                    done, todo = carry_audit(Path(args.carry_audit), rd / "events_audit.csv")
                    print(f"[events] carried audit decisions for {done} events; {todo} still need auditing "
                          f"in {rd / 'events_audit.csv'}")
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


def init_from(cfg, source):
    """Start a new run from an existing run's screening + trajectories. Refuses unless the model, provider,
    generation settings, data sample, screening and trajectory settings are identical: events depend on the
    model's own answers, so mixing them across settings would be invalid."""
    import shutil
    from pathlib import Path

    if not source:
        sys.exit("init-from needs --source runs/<existing_run>")
    src = Path(source)
    if not (src / "config.yaml").exists() or not (src / "trajectories.jsonl").exists():
        sys.exit(f"{src} has no config.yaml/trajectories.jsonl; is it a completed run directory?")
    from .config import Config

    old, new = Config.load(src / "config.yaml").to_dict(), cfg.to_dict()  # both with defaults resolved
    keys = {"model": ["backend", "model_id", "base_url", "extra_body"], "generation": None,
            "data": ["name", "split", "n_screen", "seed"], "screen": None,
            "trajectories": ["n_agents", "max_rounds", "stop_on_consensus"]}
    diffs = []
    for sec, fields in keys.items():
        o, n = old.get(sec, {}) or {}, new.get(sec, {}) or {}
        for k in (fields or sorted(set(o) | set(n))):
            if o.get(k) != n.get(k):
                diffs.append(f"{sec}.{k}: {o.get(k)!r} (source) vs {n.get(k)!r} (new)")
    if diffs:
        sys.exit("init-from refused; these settings differ from the source run:\n  " + "\n  ".join(diffs))
    dst = cfg.path
    if (dst / "trajectories.jsonl").exists():
        sys.exit(f"{dst} already has trajectories.jsonl; refusing to overwrite.")
    copied = []
    for name in INIT_FROM_FILES:
        if (src / name).exists():
            shutil.copy(src / name, dst / name)
            copied.append(name)
    print(f"[init-from] copied {len(copied)} files from {src} to {dst}: {', '.join(copied)}")
    print("[init-from] next: crp events --config <cfg> --carry-audit " + str(src / "events_audit.csv"))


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
