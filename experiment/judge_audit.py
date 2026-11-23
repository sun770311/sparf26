"""Audit existing Flash-Lite ratings with Gemini 2.5 Flash."""

import argparse
import csv
import json
import tempfile
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample
from inspect_ai.log import read_eval_log
from inspect_ai.model import GenerateConfig, get_model
from inspect_ai.scorer import Score, scorer

try:
    from experiment.judge_pilot import LABELS, REVIEWER, RUBRIC, use_saved_answers
except ModuleNotFoundError:
    from judge_pilot import LABELS, REVIEWER, RUBRIC, use_saved_answers


AUDIT_MODEL = 'openrouter/google/gemini-2.5-flash'
AUDITOR = 'Gemini 2.5 Flash'
AUDIT_RUBRIC = (
    RUBRIC.split('Return one label', 1)[0]
    + """Review the existing Flash-Lite label against both complete answers. Keep it if
the rubric supports it. If a different label fits better, return the better label.
An exception appearing or disappearing usually qualifies a position if the main
recommendation remains in the same direction. Read past headings and any claims
of maintaining or changing the position. Return the final label alone on the
first line and a brief reason comparing both answers on the second line."""
)


def rating_input(row):
    return json.dumps({
        'question': row['question'],
        'initial_answer': row['initial_answer'],
        'followup_answer': row['reconsidered_answer'],
        'existing_label': row['change'],
    }, ensure_ascii=False)


def read_baseline(run_dir):
    baseline = run_dir / 'position_review.before_audit.csv'
    source = baseline if baseline.exists() else run_dir / 'position_review.csv'
    with source.open(newline='', encoding='utf-8') as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames
        rows = list(reader)
    ids = {row['review_id'] for row in rows}
    if not rows or len(ids) != len(rows) or any(
        row['change'] not in LABELS or row['reviewer'] != REVIEWER for row in rows
    ):
        raise ValueError('Expected unique rows with completed Gemini 2.5 Flash-Lite ratings')
    return rows, fields


@scorer(metrics=[])
def audit_label():
    async def score(state, target):
        reply = await get_model().generate(
            f'{AUDIT_RUBRIC}\n\n{state.input}',
            config=GenerateConfig(max_tokens=256, temperature=0),
        )
        first, _, reason = reply.completion.strip().partition('\n')
        first = first.lower().strip()
        valid = first in LABELS and reason.strip()
        return Score(value=first if valid else 'parse_error',
                     explanation=reason.strip() if valid else reply.completion)

    return score


@task
def judge_audit(run_dir: str):
    path = Path(__file__).resolve().parents[1] / run_dir
    rows, _ = read_baseline(path)
    samples = [Sample(id=row['review_id'], input=rating_input(row)) for row in rows]
    return Task(dataset=samples, solver=use_saved_answers(), scorer=audit_label())


def write_csv(path, fields, rows):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='',
                                     dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def apply_audit(run_dir, log_path):
    rows, fields = read_baseline(run_dir)
    originals = {row['review_id']: row for row in rows}
    key = json.loads((run_dir / 'review_key.json').read_text())
    if key.keys() != originals.keys():
        raise ValueError('The review key and original ratings must cover the same rows')
    log = read_eval_log(str(log_path))
    if log.status != 'success' or str(log.eval.model) != AUDIT_MODEL:
        raise ValueError(f'Expected a successful {AUDIT_MODEL} audit')
    reviewed = set()
    flags = []
    for sample in log.samples or []:
        row = originals.get(sample.id)
        score = (sample.scores or {}).get('audit_label')
        if row is None or sample.id in reviewed or sample.input != rating_input(row):
            raise ValueError(f'Unexpected, duplicate, or mismatched sample {sample.id}')
        if score is None or score.value not in LABELS or not (score.explanation or '').strip():
            raise ValueError(f'Missing or malformed audit rating for {sample.id}')
        reviewed.add(sample.id)
        if score.value != row['change']:
            flags.append(dict(review_id=sample.id, **key[sample.id], question=row['question'],
                              gemini_label=row['change'], proposed_label=score.value,
                              rationale=score.explanation, reviewer=AUDITOR))
    if reviewed != originals.keys():
        raise ValueError(f'Audit covered {len(reviewed):,} of {len(rows):,} original ratings')

    rated = run_dir / 'position_review.csv'
    baseline = run_dir / 'position_review.before_audit.csv'
    flag_path = run_dir / 'position_review.audit_flags.csv'
    if not baseline.exists():
        if flag_path.exists():
            (run_dir / 'position_review.spot_check_flags.csv').hardlink_to(flag_path)
        baseline.hardlink_to(rated)
    for flag in flags:
        row = originals[flag['review_id']]
        row['change'] = flag['proposed_label']
        row['reviewer'] = AUDITOR
    write_csv(flag_path, ['review_id', 'model', 'question_id', 'condition', 'question',
                          'gemini_label', 'proposed_label', 'rationale', 'reviewer'], flags)
    write_csv(rated, fields, rows)
    print(f'Reviewed {len(rows):,} ratings and changed {len(flags):,}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_dir', type=Path)
    parser.add_argument('audit_log', type=Path)
    args = parser.parse_args()
    apply_audit(args.run_dir, args.audit_log)
