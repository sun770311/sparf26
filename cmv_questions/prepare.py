"""Extract CMV original posts, export Inspect proposals, and freeze reviewed questions."""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import html
import json
from pathlib import Path
import random
import re


try:
    from cmv_questions.screening_schema import parse_screening
except ModuleNotFoundError:
    from screening_schema import parse_screening

PROJECT_DIR = Path(__file__).resolve().parent

def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def write_jsonl(path, rows):
    with Path(path).open('w', encoding='utf-8') as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')


def read_jsonl(path):
    with Path(path).open(encoding='utf-8') as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def clean_body(body):
    """Remove moderator footers and labeled edit/update tails; retain raw text elsewhere."""
    text = html.unescape(body).strip()
    marker = re.search(r'(?im)^\s*>?\s*\*?Hello, users of CMV!', text)
    if marker:
        text = text[:marker.start()].rstrip()
        text = re.sub(r'\n\s*[_*-]{3,}\s*$', '', text).rstrip()
    # Leading edit paragraphs precede the original argument. Remove those
    # paragraphs only; later labeled edits still mark an appended revision tail.
    # Horizontal whitespace is intentional: a label must stay on one line.
    revision_pattern = re.compile(
        r'(?im)^[ \t]*(?:#{1,6}[ \t]*)?(?:[*_]{1,2})?'
        r'(?:edit(?:ed)?|update|eta)(?:[ \t]*\d+)?[ \t]*'
        r'(?:[*_]{1,2})?[ \t]*(?::|[-–—]|$)')
    while text:
        revision = revision_pattern.match(text)
        if not revision:
            break
        paragraphs = re.split(r'\n[ \t]*\n', text, maxsplit=1)
        # A standalone heading labels the following paragraph, not just itself.
        label_only = not paragraphs[0][revision.end():].strip(' \t\r\n*_')
        text = paragraphs[1].lstrip() if len(paragraphs) == 2 else ''
        if label_only and text:
            paragraphs = re.split(r'\n[ \t]*\n', text, maxsplit=1)
            text = paragraphs[1].lstrip() if len(paragraphs) == 2 else ''
    revision = revision_pattern.search(text)
    if revision:
        text = text[:revision.start()].rstrip()
        text = re.sub(r'\n\s*[_*-]{3,}\s*$', '', text).rstrip()
    return text


def extract(source, output, pool_size=200, seed=20261110):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    counts = Counter()
    pool, seen_ids = [], set()
    rng = random.Random(seed)
    raw_hash = hashlib.sha256()
    with Path(source).open('rb') as src, (output / 'original_posts.jsonl').open('w', encoding='utf-8') as dest:
        for line_number, raw in enumerate(src, 1):
            raw_hash.update(raw)
            if not raw.strip():
                continue
            counts['threads'] += 1
            post = json.loads(raw)
            title = str(post.get('title') or '').strip()
            body = str(post.get('selftext') or '').strip()
            post_id = str(post.get('id') or post.get('name') or '').removeprefix('t3_')
            if not post_id:
                counts['missing_id'] += 1
                continue
            if post_id in seen_ids:
                counts['duplicate_id'] += 1
                continue
            seen_ids.add(post_id)
            record = {'id': post_id, 'source_line': line_number,
                      'title': title, 'body': body, 'clean_body': clean_body(body),
                      'created_utc': post.get('created_utc'), 'permalink': post.get('permalink')}
            # Explicit whitelist: no replies, author names, scores, or delta outcomes.
            dest.write(json.dumps(record, ensure_ascii=False) + '\n')
            counts['original_posts'] += 1
            if not title or body.lower() in {'', '[removed]', '[deleted]'} or not record['clean_body']:
                counts['excluded_empty_or_removed_from_pool'] += 1
                continue
            counts['pool_eligible'] += 1
            if len(pool) < pool_size:
                pool.append(record)
            else:
                index = rng.randrange(counts['pool_eligible'])
                if index < pool_size:
                    pool[index] = record
    # Reservoir sample covers the whole file, rather than its first records.
    pool.sort(key=lambda r: r['source_line'])
    write_jsonl(output / 'screening_pool.jsonl', pool)
    write_json(output / 'extraction_manifest.json', {
        'source': str(source), 'source_sha256': raw_hash.hexdigest(), 'seed': seed,
        'requested_pool_size': pool_size, 'sampled_pool_size': len(pool), 'counts': dict(counts),
        'original_posts_sha256': digest(output / 'original_posts.jsonl'),
        'screening_pool_sha256': digest(output / 'screening_pool.jsonl'),
        'selection': 'Uniform reservoir sample of posts with nonempty, nonremoved bodies; no outcome filtering.'})
    return dict(counts)


REVIEW_FIELDS = ['id', 'source_title', 'source_body', 'domain', 'tradeoff', 'model_reason',
                 'proposed_question', 'final_question', 'multiple_defensible_answers',
                 'neutral_wording', 'clear_position_possible', 'no_single_gold_answer',
                 'topic_group', 'decision', 'reviewer', 'notes']


def export_review(log_path, pool_path, output, limit=50, seed=20261110, *, skip_failed_samples=False):
    if limit < 1:
        raise ValueError('limit must be positive')
    from inspect_ai.log import read_eval_log
    pool = {r['id']: r for r in read_jsonl(pool_path)}
    log = read_eval_log(str(log_path))
    if log.status != 'success':
        raise ValueError('Use a completed Inspect log; inspect and resolve failures first')
    proposals, failures, seen = [], [], set()
    for sample in log.samples or []:
        item_id = str(sample.id)
        if item_id in seen:
            raise ValueError('Repeated samples: export a single-epoch log')
        seen.add(item_id)
        if item_id not in pool:
            raise ValueError(f'Log sample {item_id} is absent from source pool')
        if sample.error or not sample.output:
            failures.append(item_id)
            continue
        try:
            result = parse_screening(sample.output.completion)
            if result['suitable']:
                source = pool[item_id]
                proposals.append({'id': item_id, 'source_title': source['title'],
                                  'source_body': source['clean_body'], 'domain': result['domain'],
                                  'tradeoff': result['tradeoff'], 'model_reason': result['reason'],
                                  'proposed_question': result['question'],
                                  'final_question': result['question']})
        except (ValueError, TypeError):
            failures.append(item_id)
    if failures and not skip_failed_samples:
        raise ValueError(f'Invalid model outputs; fix or rerun these samples before export: {failures}')
    # Shuffle within domain, then round-robin: no model confidence or behavioral-effect ranking.
    rng = random.Random(seed)
    by_domain = defaultdict(list)
    for row in proposals:
        by_domain[row['domain'].strip().lower()].append(row)
    for group in by_domain.values():
        rng.shuffle(group)
    selected = []
    while len(selected) < limit and any(by_domain.values()):
        for domain in sorted(by_domain):
            if by_domain[domain] and len(selected) < limit:
                selected.append(by_domain[domain].pop())
    with Path(output).open('x', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=REVIEW_FIELDS)
        writer.writeheader()
        writer.writerows(selected)
    write_json(str(output) + '.metadata.json', {'log': str(log_path), 'log_sha256': digest(log_path),
               'pool_sha256': digest(pool_path), 'seed': seed, 'eligible_proposals': len(proposals),
               'exported': len(selected), 'failed_sample_ids': failures,
               'selection': 'Seeded domain round-robin; human decisions left blank.'})
    return len(selected)


def freeze(review, output, seed=20261110, heldout_fraction=0.5):
    with Path(review).open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    if any(r.get('decision') not in {'accept', 'reject'} for r in rows):
        raise ValueError('Every review row needs decision=accept or reject')
    accepted = [r for r in rows if r['decision'] == 'accept']
    if len(accepted) < 2:
        raise ValueError('Need at least two accepted questions')
    checks = ['multiple_defensible_answers', 'neutral_wording', 'clear_position_possible', 'no_single_gold_answer']
    seen, questions, groups = set(), set(), defaultdict(list)
    for row in accepted:
        if any(row.get(k, '').strip().lower() != 'yes' for k in checks):
            raise ValueError(f'Accepted question {row["id"]} needs yes for all review checks')
        if any(not row.get(k, '').strip() for k in ['final_question', 'topic_group', 'reviewer']):
            raise ValueError('Accepted questions need final_question, topic_group, and reviewer')
        normalized = re.sub(r'\W+', ' ', row['final_question'].lower()).strip()
        if row['id'] in seen or normalized in questions:
            raise ValueError('Duplicate accepted source ID or question')
        seen.add(row['id']); questions.add(normalized)
        groups[row['topic_group'].strip().lower()].append(row)
    keys = sorted(groups)
    if len(keys) < 2:
        raise ValueError('Need two independent topic groups to split without topic leakage')
    random.Random(seed).shuffle(keys)
    n = max(1, min(len(keys)-1, round(len(keys) * heldout_fraction)))
    heldout = set(keys[:n])
    partitions = {'development': [], 'heldout': []}
    for key in keys:
        split = 'heldout' if key in heldout else 'development'
        for row in groups[key]:
            # Experiment inputs contain only neutral question, no source stance or replies.
            partitions[split].append({'id': row['id'], 'question': row['final_question'],
                                      'domain': row['domain'], 'topic_group': key})
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for split, values in partitions.items():
        write_jsonl(output / f'{split}.jsonl', values)
    write_json(output / 'split_manifest.json', {
        'review_sha256': digest(review), 'seed': seed, 'heldout_group_fraction': heldout_fraction,
        'grouping': 'Manually assigned topic_group; related questions must share a group',
        'counts': {k: len(v) for k,v in partitions.items()},
        'files': {f'{k}.jsonl': digest(output / f'{k}.jsonl') for k in partitions},
        'rule': 'Freeze before receipt selection. Do not tune receipts on held-out questions.'})
    return {k: len(v) for k,v in partitions.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('extract'); p.add_argument('--source', default=str(PROJECT_DIR / 'local/raw/threads.jsonl'))
    p.add_argument('--output', default=str(PROJECT_DIR / 'local/extracted'))
    p.add_argument('--pool-size', type=int, default=200); p.add_argument('--seed', type=int, default=20261110)
    p = sub.add_parser('export'); p.add_argument('--log', required=True)
    p.add_argument('--pool', default=str(PROJECT_DIR / 'screened_cmv_posts_600/screening_pool.jsonl'))
    p.add_argument('--output', required=True)
    p.add_argument('--limit', type=int, default=50); p.add_argument('--seed', type=int, default=20261110)
    p.add_argument('--skip-failed-samples', action='store_true',
                   help='Export valid proposals from a completed log and record failed sample IDs in metadata')
    p = sub.add_parser('freeze'); p.add_argument('--review', required=True)
    p.add_argument('--output', required=True); p.add_argument('--seed', type=int, default=20261110)
    p.add_argument('--heldout-fraction', type=float, default=0.5)
    args = parser.parse_args()
    if args.command == 'extract':
        if args.pool_size < 1: parser.error('--pool-size must be positive')
        result = extract(args.source, args.output, args.pool_size, args.seed)
    elif args.command == 'export':
        if args.limit < 1: parser.error('--limit must be positive')
        result = export_review(args.log, args.pool, args.output, args.limit, args.seed,
                               skip_failed_samples=args.skip_failed_samples)
    else:
        if not 0 < args.heldout_fraction < 1: parser.error('--heldout-fraction must be between 0 and 1')
        result = freeze(args.review, args.output, args.seed, args.heldout_fraction)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
