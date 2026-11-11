"""Score disclosure receipts against same-condition A1 anchors (Python 3.10+)."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import tempfile
from difflib import SequenceMatcher

RECEIPTS_DIR = Path(__file__).resolve().parent

STS_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
STATUS_WORDS = {'not', 'no', 'neither', 'both', 'but', 'and', 'without'}
METRICS = ['sts_similarity_r', 'sts_similarity_s', 'pair_structure_similarity']


def structure_similarity(recorded: str, shared: str) -> float:
    def tokens(text):
        return ['<STATUS>' if t in STATUS_WORDS else t
                for t in re.findall(r"\w+|[^\w\s]", text.lower())]
    return SequenceMatcher(None, tokens(recorded), tokens(shared), autojunk=False).ratio()


def load_receipts(path):
    with Path(path).open(newline='', encoding='utf-8-sig') as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames or [])
        required = {'id', 'recorded_receipt', 'shared_receipt'}
        if not required.issubset(fields) or len(fields) != len(set(fields)):
            raise ValueError('CSV needs unique headers including id, recorded_receipt, shared_receipt')
        rows = list(reader)
    seen = set()
    for number, row in enumerate(rows, 2):
        if None in row or any(row.get(k) is None for k in fields):
            raise ValueError(f'CSV row {number} has the wrong number of cells')
        if any(not row[k].strip() for k in required):
            raise ValueError(f'CSV row {number} has an empty ID or receipt')
        if row['id'] in seen:
            raise ValueError(f'Duplicate ID: {row["id"]}')
        seen.add(row['id'])
    if 'A1' not in seen:
        raise ValueError('Exactly one A1 anchor row is required')
    return fields, rows


def score_sts(rows, batch_size, device, revision):
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(STS_MODEL, revision=revision, device=device)
    texts = [row[col] for row in rows for col in ('recorded_receipt', 'shared_receipt')]
    vectors = model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                           convert_to_numpy=True, show_progress_bar=True)
    anchor = next(i for i, row in enumerate(rows) if row['id'] == 'A1')
    for i, row in enumerate(rows):
        for offset, suffix in enumerate(('r', 's')):
            row[f'sts_similarity_{suffix}'] = float(vectors[2*i+offset] @ vectors[2*anchor+offset])
    return {'model': STS_MODEL, 'requested_revision': revision,
            'resolved_revision': getattr(model[0].auto_model.config, '_commit_hash', None)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=RECEIPTS_DIR / 'receipt_pairs.csv')
    parser.add_argument('--output', type=Path, default=RECEIPTS_DIR / 'receipt_pairs_scored.csv')
    parser.add_argument('--metrics', nargs='+', choices=['sts', 'structure'],
                        default=['sts', 'structure'])
    parser.add_argument('--batch-size', type=int, default=16)
    parser.add_argument('--device', help='Computing device, such as cpu, cuda, or mps')
    parser.add_argument('--sts-revision', default='main', help='Hugging Face revision or commit SHA')
    args = parser.parse_args(argv)
    if args.batch_size < 1:
        parser.error('--batch-size must be positive')
    if args.input.resolve() == args.output.resolve():
        parser.error('--output must differ from --input to preserve the source')
    selected = set(args.metrics)
    if not selected:
        parser.error('No metrics selected')
    try:
        fields, rows = load_receipts(args.input)
        source_hash = hashlib.sha256(args.input.read_bytes()).hexdigest()
        provenance = {}
        if 'sts' in selected:
            provenance['sts'] = score_sts(rows, args.batch_size, args.device, args.sts_revision)
        if 'structure' in selected:
            for row in rows:
                row['pair_structure_similarity'] = structure_similarity(row['recorded_receipt'], row['shared_receipt'])
        for field in METRICS:
            if field not in fields:
                fields.append(field)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w', newline='', encoding='utf-8',
                                         dir=args.output.parent, delete=False) as stream:
            temporary = Path(stream.name)
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        temporary.replace(args.output)
        metadata = {'input': str(args.input), 'input_sha256': source_hash,
                    'output_sha256': hashlib.sha256(args.output.read_bytes()).hexdigest(),
                    'anchor_id': 'A1', 'rows': len(rows), 'computed_metrics': sorted(selected),
                    'models': provenance, 'structure_tokenization': r'\w+|[^\w\s]',
                    'status_words': sorted(STATUS_WORDS),
                    'note': 'Unselected metric columns are preserved from input, not recomputed.'}
        args.output.with_suffix(args.output.suffix + '.metadata.json').write_text(
            json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
    except ImportError as exc:
        parser.exit(1, f'Missing model dependency: {exc}. Install: python -m pip install -r requirements.txt\n')
    except ValueError as exc:
        parser.exit(1, f'{exc}\n')
    print(f'Scored {len(rows)} receipt pairs: {args.output}')


if __name__ == '__main__':
    main()
