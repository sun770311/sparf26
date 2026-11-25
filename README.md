# ChangeMyView disclosure-receipt study

## Project overview

- **Motivation and goal.** In multi-agent systems, a model may be told that another agent saw its answer. We ask whether that cue changes how often the model revises a recommendation when it is asked to reconsider without new evidence.
- **Expectation and result.** The earlier pilot suggested that Shared might prompt more revisions than Recorded. Across 4,120 usable matched pairs in the full GPT review, the difference was **+1.19 percentage points** (95% question-bootstrap interval **−0.32 to +2.70**), leaving the direction uncertain. [Study results](experiment/README.md#results-of-the-230-question-study)
- **What looks promising.** The estimated change rates rose from roughly one in ten under Flash-Lite to more than one in four under the Flash audit and GPT review, while the pooled gap ranged from **+0.97 to +1.19 percentage points** across all three rating stages. [Rating comparison](experiment/README.md#results-of-the-230-question-study)
- **Limitations.** The experiment tests what models were told about sharing, and no answers were actually sent to other agents. Model and wording coverage was uneven, and the question-bootstrap intervals capture variation across questions using the saved labels, leaving judge disagreement outside the intervals.
- **Next steps.** Blindly validate a sample of matched pairs with human reviewers, then test promising wordings on a balanced set of questions shared across models. A separate comparison of the two follow-up answers could measure how often their final recommendations differ.

## Reproduce the pipeline

The repository includes the [three-stage ratings](experiment/disclosure_receipt_study_230_questions/position_review_three_stages.csv), [question key](experiment/disclosure_receipt_study_230_questions/question_type_key.json), and [GPT-based summary](experiment/disclosure_receipt_study_230_questions/summary.json). All 30,337 final labels in the local study `position_review.csv` are attributed to GPT-6.2 Sol Light. To replay the saved study, place the local generation file and both full-study Inspect logs at the paths shown below, then run the commands from the repository root in the same shell.

## Setup

Use Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r cmv_questions/requirements.txt

study="$PWD/experiment/disclosure_receipt_study_230_questions"
screening="$PWD/cmv_questions/screened_cmv_posts_600"
work_dir="$(mktemp -d "${TMPDIR:-/tmp}/cmv-study.XXXXXX")"
run_dir="$work_dir/study"
mkdir "$run_dir"
```

## 1. Reproduce the disclosure receipt scores

The experiment uses the saved 25-pair bank and its reviewed labels. To recompute the similarity scores, use the embedding revision recorded for the original scoring run. [Receipt bank and scoring](disclosure_receipts/receipt_pairs.md)

```bash
python -m pip install -r requirements.txt
python disclosure_receipts/score_disclosure_pairs.py \
  --input disclosure_receipts/receipt_pairs.csv \
  --output "$work_dir/receipt_pairs_rescored.csv" \
  --metrics structure sts \
  --sts-revision 1110a243fdf4706b3f48f1d95db1a4f5529b4d41
```

## 2. Replay question screening and reproduce the split

Use the saved 600-post sample and screening log to re-export the 281 proposals. Freeze the saved, human-reviewed CSV to reproduce the 122 development and 108 held-out questions. [Question preparation](cmv_questions/README.md)

```bash
screen_log="$screening/logs/2026-11-20T09-21-44-00-00_screen-and-rewrite_EQw38vbMSyz422Wm8MgzST.eval"

python cmv_questions/prepare.py export \
  --log "$screen_log" \
  --pool "$screening/screening_pool.jsonl" \
  --output "$work_dir/review_candidates.csv" \
  --limit 600 --skip-failed-samples

python cmv_questions/prepare.py freeze \
  --review "$screening/review_candidates.csv" \
  --output "$work_dir/frozen_questions" \
  --seed 20261120 --heldout-fraction 0.5
```

## 3. Recreate the review snapshot

The saved plan contains the exact questions, receipt wordings, and model settings. Use it with the saved generations to reproduce the 30,337-row review snapshot. [Experiment setup](experiment/README.md)

```bash
cp "$study/plan.json" "$study/results.jsonl" "$run_dir/"

python experiment/run.py review --run-dir "$run_dir"
mv "$run_dir/position_review.csv" "$run_dir/position_review.before_ratings.csv"
```

## 4. Export Gemini 2.5 Flash-Lite ratings

Replay the completed Inspect log against the blank review snapshot. [Flash-Lite judging](experiment/README.md#gemini-25-flash-lite-position-review)

```bash
judge_log="$study/judge_logs/2026-11-23T20-23-36-00-00_judge-pilot_cMZHdsKcuE2HKYb5tBXKop.eval"

python experiment/judge_pilot.py --write-ratings "$run_dir" "$judge_log"
```

## 5. Apply the Gemini 2.5 Flash audit

Replay the completed audit to update ratings, write `position_review.audit_flags.csv`, and preserve the original ratings in `position_review.before_audit.csv`. [Flash audit](experiment/README.md#gemini-25-flash-audit-of-the-flash-lite-ratings)

```bash
audit_log="$study/audit_logs/2026-11-23T20-54-27-00-00_judge-audit_h6ba7kis4EVG2SvvuovWhF.eval"

python experiment/judge_audit.py "$run_dir" "$audit_log"
```

## 6. Summarize the full GPT review

The command reads the saved `gpt_review` column and reports usable matched pairs and Shared-minus-Recorded change rates by model and receipt wording. [Results and question-domain analysis](experiment/README.md#results-of-the-230-question-study)

```bash
python experiment/run.py summarize --run-dir "$run_dir" \
  --three-stage-review "$study/position_review_three_stages.csv"
diff -u "$study/summary.json" "$run_dir/summary.json"
```

To regenerate the summary from the existing study directory, run:

```bash
python experiment/run.py summarize --run-dir "$study" \
  --three-stage-review "$study/position_review_three_stages.csv"
```

## Optional live reruns

Export `OPENROUTER_API_KEY` in your shell before running these commands. Fresh model calls can produce different outputs and incur API charges.

### Screen the saved CMV sample

```bash
inspect eval cmv_questions/curate.py \
  --model openrouter/google/gemini-3.1-pro-preview \
  -T pool="$screening/screening_pool.jsonl" \
  --log-dir "$work_dir/screening_logs"

read -r -p 'Completed screening log path: ' live_screen_log
python cmv_questions/prepare.py export \
  --log "$live_screen_log" --pool "$screening/screening_pool.jsonl" \
  --output "$work_dir/live_review_candidates.csv" --limit 600
```

### Generate from the saved study plan

Use a fresh run directory for new generations. The follow-up command attempts all eligible work remaining in the saved plan.

```bash
live_run="$work_dir/live_study"
mkdir "$live_run"
cp "$study/plan.json" "$live_run/"

python experiment/run.py run --run-dir "$live_run" --stage initial
python experiment/run.py run --run-dir "$live_run" --stage followup
```

### Rate and audit a fresh review snapshot

Export a blank review from the new generations. Enter the completed log path when prompted after each judging pass.

```bash
python experiment/run.py review --run-dir "$live_run"
mv "$live_run/position_review.csv" "$live_run/position_review.before_ratings.csv"

inspect eval experiment/judge_pilot.py \
  --model openrouter/google/gemini-2.5-flash-lite \
  -T sample="$live_run/position_review.before_ratings.csv" \
  --log-dir "$live_run/judge_logs"
```

```bash
read -r -p 'Completed Flash-Lite log path: ' live_judge_log
python experiment/judge_pilot.py --write-ratings "$live_run" "$live_judge_log"

inspect eval experiment/judge_audit.py \
  --model openrouter/google/gemini-2.5-flash \
  -M reasoning_enabled=false \
  -T run_dir="$live_run" \
  --log-dir "$live_run/audit_logs"
```

```bash
read -r -p 'Completed Flash audit log path: ' live_audit_log
python experiment/judge_audit.py "$live_run" "$live_audit_log"
python experiment/run.py summarize --run-dir "$live_run"
```

[Earlier ARC-Challenge and HotpotQA work](archive/ARCHIVE.md)
