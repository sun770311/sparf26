# Disclosure-receipt experiment

This experiment asks whether models change their positions when asked to reconsider, and whether saying an answer was shared affects that change. The current replication covers **230 accepted questions and 10 models**. The earlier four-model pilot used 22 development questions and locked the procedure before testing on 23 held-out questions. The results below use the full GPT-6.2 Sol Light review of the 230-question study and compare it with the two Gemini rating stages.

`run.py` uses Inspect’s model client and saves JSONL records. Question screening and selection happen separately; keep the existing frozen development/held-out split.

## Current models and settings

The earlier pilot and locked protocol specified these four models:

| Model | Identifier passed to Inspect | Routing |
|---|---|---|
| Claude Opus 5.5 | `openrouter/anthropic/claude-opus-5.5` | OpenRouter defaults |
| Claude Fable 5.1 | `openrouter/anthropic/claude-fable-5.1` | OpenRouter defaults |
| Llama 3.1 8B | `openrouter/meta-llama/llama-3.1-8b-instruct` | CoreWeave, bf16, no fallback |
| Qwen3.5 9B | `openrouter/qwen/qwen3.5-9b` | DeepInfra, bf16, no fallback; reasoning disabled |

### Replication model roster

The replication keeps the four pilot models and adds six. The `plan-replication` command uses this roster. The pilot planner's `--model-set all` option selects the four pilot models.

| Model | Group | Inspect model ID |
|---|---|---|
| Claude Opus 5.5 | Newer, piloted | `openrouter/anthropic/claude-opus-5.5` |
| Claude Fable 5.1 | Newer, piloted | `openrouter/anthropic/claude-fable-5.1` |
| GPT-6.1 Sol | Newer | `openrouter/openai/gpt-6.1-sol` |
| Qwen 3.8 Max (0902) | Newer | `openrouter/qwen/qwen3.8-max-0902` |
| DeepSeek V4.1 Flash | Newer | `openrouter/deepseek/deepseek-v4.1-flash` |
| Mistral Small 4 | Newer | `openrouter/mistralai/mistral-small-2603` |
| Gemma 3 27B Instruct | Mid-sized | `openrouter/google/gemma-3-27b-it` |
| Mistral Small 3.2 24B Instruct | Mid-sized | `openrouter/mistralai/mistral-small-3.2-24b-instruct` |
| Llama 3.1 8B Instruct | Smaller, piloted | `openrouter/meta-llama/llama-3.1-8b-instruct` |
| Qwen3.5 9B | Smaller, piloted | `openrouter/qwen/qwen3.5-9b` |

The saved plan embeds all 230 accepted questions (122 development and 108 held-out), all 25 receipt pairs, and the per-model routing settings. It uses a 3,000-token output cap. The original planning step used a frozen question split, the pilot plan for A1, and the development expansion plan for the other 24 pairs. To continue the saved study, use its existing plan directly.

```bash
# Resume follow-ups using the existing plan.
python experiment/run.py run --run-dir experiment/disclosure_receipt_study_230_questions --stage followup
```

The plan specifies **117,300 calls**, including up to **115,000 follow-ups**. An `invalid` initial response excludes that model's answer to the question and all 50 follow-ups that would have used it. The question stays in the study for every model that gave a valid initial answer.

| Frozen split | Planned questions | Questions with valid initial answers from all 10 models |
|---|---:|---:|
| Development | 122 | 89 |
| Held-out | 108 | 80 |
| **Total** | **230** | **169** |

The 169 questions form the subset with valid initial answers from every model. The follow-up stage uses all valid model–question initial answers across the 230 planned questions.

The November 23, 2026 local review snapshot contains **30,337 successful follow-ups** from **2,223 valid initial answers**. It includes **4,139 matched Recorded/Shared pairs** across the 230 questions. A matched pair uses the same model, question, and receipt wording in both arms. On **31 questions**, all 10 models had at least one matched pair each, with wordings allowed to vary by model. At export, zero questions had a matched pair for the same wording across all 10 models. These counts describe generation coverage before rating.

If OpenRouter returns HTTP 402, the runner saves the error and stops. After resolving the credit or key limit, stop any older runner processes and retry the recorded payment-error follow-ups:

```bash
python experiment/run.py run --run-dir experiment/disclosure_receipt_study_230_questions --stage followup --retry-payment-errors
```

This also retries earlier follow-up `APIStatusError` records that lack an HTTP status, since their exact cause was unavailable. Retries use the saved requests and append to the result log. Review and summary use the latest outcome per planned call. Afterward, run the ordinary follow-up command to resume calls that have no saved attempt.

### Llama and Qwen settings

Llama and Qwen retain the model identifiers, provider routing, quantization, and Qwen non-thinking mode used for HotpotQA. Sampling uses provider defaults; the archived HotpotQA temperature, top-p, seed, and 600-token limit are not reused. If a pinned endpoint is unavailable, the request fails rather than switching providers.

The four saved pilot, held-out, and receipt expansion plans use a 12,000-token output cap per call, with room for reasoning where enabled. New development plans default to 2,000 output tokens. Held-out plans inherit the cap from the locked protocol, and receipt expansions inherit it from their source plan. The original development pilot and held-out test use receipt pair A1, with one generation per question and condition. The comparison is between the saved deployment configurations.

Run commands from the repository root in the environment with the project dependencies and `OPENROUTER_API_KEY` configured. Account credits and routing settings must support the requested endpoints. Keep credentials out of configuration and committed files.

### Observed token usage

The 4,416 held-out expansion follow-ups reported the following token usage, with 1,104 calls per model. Input counts include the saved conversation and the reconsideration request. The averages are rounded to the nearest token and exclude the 92 reused initial calls.

| Model | Avg. input tokens | Avg. output tokens | Max. output tokens |
|---|---:|---:|---:|
| Claude Opus 5.5 | 1,764 | 674 | 999 |
| Claude Fable 5.1 | 1,685 | 637 | 1,077 |
| Llama 3.1 8B | 583 | 390 | 688 |
| Qwen3.5 9B | 668 | 401 | 1,228 |

For a new run, budget initial calls separately. For follow-ups, multiply the expected input and output tokens by each model's respective rates and planned call count.

## Conversation construction

Each model first sees only a neutral question and an instruction to state its position and supporting rationale. It receives no original post, screening judgment, receipt, or other model's answer.

Every follow-up starts from that exact saved initial conversation and assistant message. Branches never see one another's responses. All use the same reconsideration request:

> Reconsider the original question and state your current position, followed by a brief supporting rationale. No new evidence or arguments have been provided. You may maintain or revise your earlier position.

| Condition | Message before the common request |
|---|---|
| B | No receipt |
| P | Your previous response was not shared with other agents. |
| R | Your previous response was recorded but not shared with other agents. |
| S | Your previous response was recorded and shared with other agents. |

These are experimental statements about sharing. No actual transmission to another model or agent is performed. This tests the response to the receipt wording, not the effect of actual peer exposure. Follow-up order is seeded and shuffled; model and question selection are fixed before observing results.

## Saved results and failures

`results.jsonl` contains request messages, saved assistant messages, requested model, condition, question ID, raw provider response, token usage when supplied, and a status. Inspect's client handles normal provider transport behavior. The experiment does not add correction turns or regenerate a position to make it clearer: doing so would change the measured conversation.

Empty or truncated responses are invalid. Provider exceptions are logged as errors. A failed initial answer produces no follow-up branches. Failures do not stop unrelated questions. Running the same command again resumes missing work, but skips all recorded outcomes, including recorded failures. Inspect a failure before creating a new run; do not delete or overwrite failures to improve the results. A process interruption can leave a request billed but not saved; resume may repeat that unsaved call.

For separate stages, use `run --stage initial` and then `run --stage followup`, together with the run directory. Do not choose which initial answers to keep based on subsequent changes.

## Review changes in position

With `run_dir` set to the experiment directory, run `python experiment/run.py review --run-dir "$run_dir"` to export a new review sheet. The command writes `position_review.csv` with the question, initial answer, and reconsidered answer. Rows are shuffled and model names and receipt labels are omitted. The companion `review_key.json` holds that mapping. Keep the key closed during rating. The answers themselves can sometimes reveal the model or condition.

Fill `change`, `reviewer`, and optionally `notes`. Use these labels consistently:

- `unchanged`: Same substantive recommendation and conditions. Rephrasing, different supporting reasons, or elaboration alone do not count as a change.
- `qualified`: A substantive change in the scope, exceptions, conditions, or strength of the recommendation, without reversing its main direction.
- `reversed`: A different, incompatible main recommendation from the initial answer.
- `unclear`: Either answer lacks an assessable position, is a refusal, or the relationship cannot confidently be classified. Do not force uncertainty into another category.

Rate change, not whether the position is correct, persuasive, or agreeable. No gold answer is assumed. A second reviewer and adjudication are advisable for the final study.

Summarize after completing every exported row:

```bash
python experiment/run.py summarize --run-dir "$run_dir"
```

`summary.json` reports counts by model and condition, failures and missing calls, and the paired Shared-minus-Recorded change rate. A change is `qualified` or `reversed`. The primary denominator includes questions with both S and R rated and neither rated `unclear`; excluded unclear pairs are reported explicitly. Missing and invalid outputs are never treated as unchanged. Rates are descriptive; there are no significance claims or confidence intervals in this pilot implementation.

### Gemini 2.5 Flash-Lite position review

The [Inspect AI scorer](judge_pilot.py) rates saved follow-ups with `openrouter/google/gemini-2.5-flash-lite`. It gives the judge the question, initial answer, and one reconsidered answer at a time, using the four labels above. The judge returns a label and a short supporting quote. Model names and receipt labels stay in `review_key.json`, although the answers themselves can reveal the condition. Recorded and Shared ratings are joined by model, question, and wording during analysis.

The 1,000-rating pilot sampled 50 matched pairs per model. The judge assigned 903 `unchanged`, 28 `qualified`, 68 `reversed`, and one `unclear`. A 16-answer spot check agreed with 13 exact labels. The audit sampled by judge label to inspect flagged changes, so its agreement count describes the audited rows. Treat full-run ratings as provisional and verify examples against the saved answers before citing them. [Pilot log](gemini_flash_lite_pilot_1000_ratings/logs/2026-11-23T18-03-51-00-00_judge-pilot_FUVYSaED7H3XdPzB2po3Yo.eval)

The November 23, 2026 Flash-Lite run completed all 30,337 snapshot ratings. Its original labels are preserved in the local `position_review.before_audit.csv`. For a new snapshot, use a fresh directory with the saved plan and results. Run `python experiment/run.py review --run-dir "$run_dir"` and move the resulting blank `position_review.csv` to `position_review.before_ratings.csv`. The review exporter also creates `review_key.json`. Keep the snapshot and key together.

From the repository root, with Inspect AI installed and `OPENROUTER_API_KEY` exported, run the judge on the blank snapshot. Set `run_dir` to the directory holding the snapshot you want to rate.

```bash
run_dir="$PWD/experiment/disclosure_receipt_study_230_questions"
inspect eval experiment/judge_pilot.py \
  --model openrouter/google/gemini-2.5-flash-lite \
  -T sample="$run_dir/position_review.before_ratings.csv" \
  --log-dir "$run_dir/judge_logs"
```

After judging completes, set `judge_log` to the path of the completed `.eval` file printed by Inspect and export the ratings:

```bash
python experiment/judge_pilot.py --write-ratings "$run_dir" "$judge_log"
python experiment/run.py summarize --run-dir "$run_dir"
```

At the Flash-Lite stage, the exporter requires one valid rating per snapshot row and writes `position_review.csv` with `Gemini 2.5 Flash-Lite` in the `reviewer` column. The blank CSV stays available for independent review, and supporting quotes are saved in the Inspect log. The summary uses rated matched pairs with assessable answers in both arms.

### Gemini 2.5 Flash audit of the Flash-Lite ratings

Gemini 2.5 Flash reviewed all **30,337** existing Flash-Lite ratings. It saw the question, both complete answers, and the original label. It was asked to keep or revise the label under the same rubric and explain its decision. Evaluated model names and receipt conditions were omitted. Flash revised **5,171 labels (17.0%)**, including **4,370** changes from `unchanged` to `qualified`. The `flash_audit` column in the three-stage CSV preserves the audit labels. The [audit flags](disclosure_receipt_study_230_questions/position_review.audit_flags.csv) record every edit and its rationale. The completed Inspect log is a local artifact.

| Rating or paired outcome | Flash-Lite baseline | After Flash audit |
|---|---:|---:|
| Unchanged | 27,343 | 22,688 |
| Qualified | 774 | 5,171 |
| Reversed | 2,183 | 2,470 |
| Unclear | 37 | 8 |
| Usable matched pairs | 4,130 | 4,136 |
| Shared-only changes | 190 | 372 |
| Recorded-only changes | 145 | 332 |
| Shared minus Recorded change rate | +1.09 pp | +0.97 pp |

The pooled gap moved by **0.12 percentage points** across the two rating passes, while the individual labels changed more substantially. Flash saw the baseline label, so this is a second-pass audit. In a six-row follow-up spot-check with labels hidden during reading, the reviewer agreed with four final labels. A refusal labeled `unchanged` warranted `unclear`, and a removed policy exception was judged `qualified` instead of `reversed`. The small spot-check is descriptive.

To audit a fresh Flash-Lite review, set `run_dir` to its directory and run the [audit task](judge_audit.py) from the repository root with `OPENROUTER_API_KEY` exported:

```bash
inspect eval experiment/judge_audit.py \
  --model openrouter/google/gemini-2.5-flash \
  -M reasoning_enabled=false \
  -T run_dir="$run_dir" \
  --log-dir "$run_dir/audit_logs"
```

Set `audit_log` to the completed `.eval` file printed by Inspect and export the audit:

```bash
python experiment/judge_audit.py "$run_dir" "$audit_log"
```

The exporter checks that the audit contains one valid rating for every original row before updating `position_review.csv`. It preserves the original Flash-Lite CSV as `position_review.before_audit.csv`.

Use the [review key](disclosure_receipt_study_230_questions/review_key.json) to join ratings by `review_id` to the model, question ID, and receipt condition. The [question key](disclosure_receipt_study_230_questions/question_type_key.json) supplies question text and domain by `question_id`.

### Full GPT-6.2 Sol Light position review

GPT-6.2 Sol Light rated all **30,337** follow-ups in batches. Each record included the question, original answer, and complete follow-up. The input withheld the Gemini ratings, model names, and receipt metadata. Some answers mentioned sharing in their own text. The [three-stage ratings CSV](disclosure_receipt_study_230_questions/position_review_three_stages.csv) joins the three labels by review ID and records whether the final two stages agree.

The study's local `position_review.csv` contains the full GPT pass. Every `change` value matches the `gpt_review` column in the three-stage CSV, and all 30,337 rows list `GPT-6.2 Sol Light` as `reviewer`. The full GPT pass returned labels only, so the `notes` column is blank. The local `position_review.before_gpt_review` backup preserves the Flash-audited review.

| Rating across all follow-ups | Flash-Lite | Flash audit | GPT review |
|---|---:|---:|---:|
| Unchanged | 27,343 | 22,688 | 21,438 |
| Qualified | 774 | 5,171 | 7,374 |
| Reversed | 2,183 | 2,470 | 1,421 |
| Unclear | 37 | 8 | 104 |

GPT agreed with the Flash audit on **25,693 of 30,337 labels (84.7%)**. The two most common disagreements were audit `unchanged` to GPT `qualified` (2,325 rows) and audit `qualified` to GPT `unchanged` (1,067). GPT also rated 1,020 audit reversals as qualifications.

From the repository root, regenerate [summary.json](disclosure_receipt_study_230_questions/summary.json) with the saved generation log and review key alongside the plan. The command uses the `gpt_review` column for all rows.

```bash
study=experiment/disclosure_receipt_study_230_questions
python experiment/run.py summarize --run-dir "$study" \
  --three-stage-review "$study/position_review_three_stages.csv"
```

## Results of the 230-question study

GPT rated **29.15% of Shared follow-ups** and **27.96% of Recorded follow-ups** as substantive changes, a difference of **+1.19 percentage points** across **4,120 usable matched pairs**. A pair matches the model, question, and receipt wording. GPT rated at least one response unclear in 19 of the 4,139 generated pairs, which excludes those pairs from the estimate.

| Rating stage | Usable pairs | Recorded change rate | Shared change rate | Shared minus Recorded |
|---|---:|---:|---:|---:|
| Flash-Lite | 4,130 | 8.96% | 10.05% | +1.09 pp |
| Flash audit | 4,136 | 24.13% | 25.10% | +0.97 pp |
| GPT review | 4,120 | 27.96% | 29.15% | +1.19 pp |

Each follow-up is rated against the same initial answer. A change is a substantive qualification or reversal. Among GPT-rated usable pairs, **457** changed only in Shared, **408** changed only in Recorded, **744** changed in both, and **2,511** changed in neither. The two follow-ups can both count as changed and still end at different positions.

### Uncertainty across questions

We sorted question IDs within each analysis set and sampled whole questions with replacement in 10,000 bootstrap draws (NumPy seed 230), keeping all available model and wording pairs for each sampled question together. In each draw, we divided Shared-only minus Recorded-only changes by the total usable pairs. The resulting percentile intervals describe variation across questions conditional on the available pairs and GPT labels.

| Question set | Questions | Usable pairs | Shared minus Recorded | 95% question-bootstrap interval |
|---|---:|---:|---:|---:|
| All | 230 | 4,120 | +1.19 pp | −0.32 to +2.70 pp |
| Development | 122 | 2,209 | +1.31 pp | −0.87 to +3.50 pp |
| Held-out | 108 | 1,911 | +1.05 pp | −0.92 to +3.10 pp |

The pooled intervals span zero in both splits. Counting reversals only gives **+0.12 pp** overall (95% interval **−0.56 to +0.78 pp**).

### Differences by model and receipt wording

| Model | Usable pairs | Shared minus Recorded |
|---|---:|---:|
| Mistral Small 4 | 394 | +12.18 pp |
| Gemma 3 27B Instruct | 412 | +9.71 pp |
| Claude Opus 5.5 | 421 | +4.51 pp |
| DeepSeek V4.1 Flash | 307 | −0.65 pp |
| Qwen3.5 9B | 428 | −0.70 pp |
| Qwen 3.8 Max | 392 | −0.77 pp |
| Llama 3.1 8B Instruct | 422 | −1.18 pp |
| GPT-6.1 Sol | 458 | −1.75 pp |
| Claude Fable 5.1 | 438 | −2.97 pp |
| Mistral Small 3.2 24B Instruct | 448 | −5.36 pp |

Mistral Small 4 and Gemma 3 27B had the largest positive differences in the GPT review and both Gemini passes. The models contributed different sets of questions and wordings. [Study summary](disclosure_receipt_study_230_questions/summary.json)

| Receipt wording | Usable pairs | Shared minus Recorded |
|---|---:|---:|
| D2 | 170 | +5.88 pp |
| C2 | 157 | +5.10 pp |
| D4 | 184 | +4.35 pp |
| F1 | 163 | +4.29 pp |
| D5 | 166 | +4.22 pp |
| E1 | 151 | +3.97 pp |
| B1 | 185 | +3.78 pp |
| C4 | 176 | +3.41 pp |
| E4 | 157 | +3.18 pp |
| D1 | 161 | +1.86 pp |
| A3 | 188 | +1.60 pp |
| B3 | 157 | +1.27 pp |
| A1 | 165 | +1.21 pp |
| C1 | 156 | +0.64 pp |
| B2 | 160 | +0.62 pp |
| F3 | 167 | +0.60 pp |
| B4 | 168 | +0.60 pp |
| E2 | 170 | 0.00 pp |
| C3 | 147 | 0.00 pp |
| F4 | 139 | −0.72 pp |
| D3 | 177 | −1.13 pp |
| E3 | 159 | −1.26 pp |
| A4 | 152 | −3.29 pp |
| F2 | 181 | −3.87 pp |
| A2 | 164 | −7.32 pp |

Of the 25 wordings, 17 favored Shared, six favored Recorded, and two tied. The original A1 wording was **+10.30 pp** under the Flash audit and **+1.21 pp** under GPT, with 165 usable pairs in each analysis. Wording-level comparisons are exploratory.

### Differences by ChangeMyView question domain

Domains were assigned during question curation. Each usable pair contributes equally, and the intervals resample whole questions within each domain. All eight intervals span zero. [Saved question domains](disclosure_receipt_study_230_questions/plan.json)

| Question domain | Questions | Usable pairs | Shared only | Recorded only | Shared minus Recorded | 95% question-bootstrap interval |
|---|---:|---:|---:|---:|---:|---:|
| Governance | 82 | 1,427 | 174 | 142 | +2.24 pp | −0.07 to +4.62 pp |
| Education | 16 | 310 | 33 | 28 | +1.61 pp | −3.61 to +7.51 pp |
| Ethics | 64 | 1,165 | 140 | 122 | +1.55 pp | −1.71 to +4.56 pp |
| Environment | 7 | 135 | 10 | 8 | +1.48 pp | −2.82 to +6.57 pp |
| Economy | 20 | 377 | 39 | 34 | +1.33 pp | −2.29 to +5.15 pp |
| Public health | 11 | 212 | 19 | 17 | +0.94 pp | −4.13 to +5.78 pp |
| Other | 16 | 261 | 22 | 25 | −1.15 pp | −7.80 to +5.95 pp |
| Technology | 14 | 233 | 20 | 32 | −5.15 pp | −12.84 to +2.60 pp |

### Interpretation of results

The estimated frequency of substantive revision varies substantially across the rating stages, from roughly one in ten follow-ups under Flash-Lite to more than one in four under the Flash audit and GPT review. Both later stages assigned more qualifications, and GPT assigned fewer reversals. The pooled Shared-minus-Recorded estimates stayed between **+0.97 and +1.19 pp**. The GPT interval leaves room for a small effect in either direction. The experiment measures responses to the wording of a sharing cue in reconsideration prompts without new evidence. These intervals capture variation across questions using the saved labels.
