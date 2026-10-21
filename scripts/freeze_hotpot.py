"""Freeze a completed full-pool HotpotQA curation for reuse across model pilots."""
import argparse
from crp.hotpot_shared import freeze_curation

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--source", default="runs/pilot_hotpot_llama")
ap.add_argument("--destination", default="data/hotpot_curated/v1")
args = ap.parse_args()
manifest = freeze_curation(args.source, args.destination)
print(f"Frozen {manifest['n_eligible']} questions from {manifest['n_candidates']} candidates at {args.destination}")
