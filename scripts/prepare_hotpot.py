"""Download the HotpotQA distractor dev set, falling back to its HF parquet mirror.

Usage: python scripts/prepare_hotpot.py
       python scripts/prepare_hotpot.py --parquet /tmp/hotpot-validation.parquet
Writes normalized original-format JSON and a source/checksum receipt, never API credentials.
"""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request


OFFICIAL = "https://curtis.ml.cmu.edu/datasets/hotpot/hotpot_dev_distractor_v1.json"
MIRROR = "https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/main/distractor/validation-00000-of-00001.parquet"


def convert_parquet(path):
    import pyarrow.parquet as pq

    rows = []
    for r in pq.read_table(path).to_pylist():
        r["_id"] = r.pop("id")
        r["context"] = list(map(list, zip(r["context"]["title"], r["context"]["sentences"])))
        r["supporting_facts"] = list(map(list, zip(r["supporting_facts"]["title"], r["supporting_facts"]["sent_id"])))
        rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", default="data/hotpot_dev_distractor_v1.json")
    ap.add_argument("--parquet", help="Convert an already downloaded HF validation parquet instead")
    args = ap.parse_args()
    output = Path(args.output)
    if output.exists():
        rows = json.loads(output.read_bytes())
        print(f"Already prepared: {output} ({len(rows)} questions)")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    if args.parquet:
        source = Path(args.parquet)
        rows, url = convert_parquet(source), MIRROR
        source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    else:
        try:
            print("Downloading official distractor development JSON...")
            with urllib.request.urlopen(OFFICIAL, timeout=20) as response:
                raw = response.read()
            rows, url = json.loads(raw), OFFICIAL
        except (OSError, ValueError) as error:
            print(f"Official host unavailable ({type(error).__name__}); trying the HotpotQA HF mirror...")
            with urllib.request.urlopen(MIRROR, timeout=60) as response:
                raw = response.read()
            import tempfile

            with tempfile.NamedTemporaryFile(suffix=".parquet") as f:
                f.write(raw)
                f.flush()
                rows = convert_parquet(f.name)
            url = MIRROR
        source_sha = hashlib.sha256(raw).hexdigest()
    if len(rows) != 7405 or any(not 2 <= len(r["context"]) <= 10 for r in rows):
        raise ValueError("Expected 7,405 development questions with two to ten context paragraphs")
    output.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    output.with_suffix(".source.json").write_text(json.dumps({
        "source_url": url, "source_sha256": source_sha,
        "normalized_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "n_questions": len(rows), "license": "CC BY-SA 4.0",
    }, indent=2) + "\n")
    print(f"Prepared {output}: {len(rows)} questions")


if __name__ == "__main__":
    main()
