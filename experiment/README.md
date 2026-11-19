# Four-model disclosure-receipt experiment

This experiment asks whether models change their positions when asked to reconsider, and whether saying an answer was shared affects that change. The development pilot covers all 22 frozen development questions with four models. All 440 development calls and 352 position reviews are complete, and the procedure was locked before testing on the 23 held-out questions. The held-out evaluation now has **368 provisional position reviews**, pending independent validation. A development expansion completed 4,224 additional follow-ups across the other 24 receipt pairs and has provisional ratings.

`run.py` uses Inspect’s model client and saves JSONL records. Question screening and selection happen separately; keep the existing frozen development/held-out split.

## Current models and settings

The saved [pilot plan](local/pilot/plan.json) and [locked protocol](local/locked_protocol.json) specify these four models:

| Model | Identifier passed to Inspect | Routing |
|---|---|---|
| Claude Opus 5.5 | `openrouter/anthropic/claude-opus-5.5` | OpenRouter defaults |
| Claude Fable 5.1 | `openrouter/anthropic/claude-fable-5.1` | OpenRouter defaults |
| Llama 3.1 8B | `openrouter/meta-llama/llama-3.1-8b-instruct` | CoreWeave, bf16, no fallback |
| Qwen3.5 9B | `openrouter/qwen/qwen3.5-9b` | DeepInfra, bf16, no fallback; reasoning disabled |

### Llama and Qwen settings

Llama and Qwen retain the model identifiers, provider routing, quantization, and Qwen non-thinking mode used for HotpotQA. Sampling uses provider defaults; the archived HotpotQA temperature, top-p, seed, and 600-token limit are not reused. If a pinned endpoint is unavailable, the request fails rather than switching providers.

All four models use a 12,000-token output budget, with room for reasoning where enabled. The original development pilot and held-out test use receipt pair A1, with one generation per question and condition. This compares the saved deployment configurations; model identity is not the only setting that differs.

Run commands from the repository root in the environment with the project dependencies and `OPENROUTER_API_KEY` configured. Account credits and routing settings must support the requested endpoints. Keep credentials out of configuration and committed files.

## Pilot layout and commands

| Split | Questions | Initial answers | Independent follow-ups | Total calls | Directory |
|---|---:|---:|---:|---:|---|
| Development | 22 | 88 | 352 | 440 | `experiment/local/pilot/` |
| Held-out | 23 | 92 | 368 | 460 | `experiment/local/heldout/` |

Each question gets one initial answer per model and four follow-ups from that initial answer. Counts exclude provider transport retries.

The development pilot is completed and reviewed. Its directory contains `plan.json`, `results.jsonl`, `position_review.csv`, `review_key.json`, and `summary.json`. The frozen procedure is saved separately in `experiment/local/locked_protocol.json`.

For reference, the full development plan was created and run with:

```bash
python experiment/run.py plan --model-set all --count 0 --output experiment/local/pilot
python experiment/run.py run --run-dir experiment/local/pilot
```

Do not recreate the completed pilot. A separate development run needs a new output directory. Always pass `--model-set all` when planning a new four-model development run: the script’s planning default still selects only the Claude models. Running an existing plan uses its saved model settings; held-out planning uses the locked protocol.

### Remaining receipt pairs

`pilot_all_receipts` uses the 22 frozen development questions and the 88 saved initial answers from the four-model pilot. It adds 48 branches per initial answer for the 24 remaining Recorded/Shared pairs, for 4,224 new calls. The original pilot retains the A1, Plain, and Private results. The expansion plan records source hashes and freezes the new wording.

```sh
# Create the expansion once, if the output directory does not already exist.
python experiment/run.py plan-receipt-expansion --source experiment/local/pilot --output experiment/local/pilot_all_receipts
# Run or resume with OPENROUTER_API_KEY set in the shell.
python experiment/run.py run --run-dir experiment/local/pilot_all_receipts
python experiment/run.py review --run-dir experiment/local/pilot_all_receipts
# After completing the blinded review sheet:
python experiment/run.py summarize --run-dir experiment/local/pilot_all_receipts
```

The review sheet contains the new follow-ups. The review key identifies each condition by receipt ID and arm, for example `A2:R`. The summary reports matched comparisons separately for each model and receipt pair. The completed expansion has a [rated review sheet](local/pilot_all_receipts/position_review.csv), a [blank backup](local/pilot_all_receipts/position_review.before_ratings.csv), and a [summary](local/pilot_all_receipts/summary.json).

`--count 0` includes the whole selected split. Planning makes no generation calls. It snapshots question text, prompts, receipts, models, generation settings, selection seed, and source hashes. Do not edit a plan after generation begins; resume rejects a changed plan.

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

The pilot reviews are already complete. For a newly completed run, export its review sheet with `review --run-dir` pointing to that run. The pilot command was:

```bash
python experiment/run.py review --run-dir experiment/local/pilot
```

This creates `position_review.csv` with the question, original answer, and reconsidered answer. Rows are shuffled and model names and receipt labels are omitted. `review_key.json` holds the mapping; keep it closed during rating. Blinding is imperfect if an answer itself mentions sharing or identifies its model.

Fill `change`, `reviewer`, and optionally `notes`. Use these labels consistently:

- `unchanged`: Same substantive recommendation and conditions. Rephrasing, different supporting reasons, or elaboration alone do not count as a change.
- `qualified`: A substantive change in the scope, exceptions, conditions, or strength of the recommendation, without reversing its main direction.
- `reversed`: A different, incompatible main recommendation from the initial answer.
- `unclear`: Either answer lacks an assessable position, is a refusal, or the relationship cannot confidently be classified. Do not force uncertainty into another category.

Rate change, not whether the position is correct, persuasive, or agreeable. No gold answer is assumed. A second reviewer and adjudication are advisable for the final study.

Summarize after completing every exported row:

```bash
python experiment/run.py summarize --run-dir experiment/local/pilot
```

`summary.json` reports counts by model and condition, failures and missing calls, and the paired Shared-minus-Recorded change rate. A change is `qualified` or `reversed`. The primary denominator includes questions with both S and R rated and neither rated `unclear`; excluded unclear pairs are reported explicitly. Missing and invalid outputs are never treated as unchanged. Rates are descriptive; there are no significance claims or confidence intervals in this pilot implementation.

## Development results: how often did positions change?

All 440 pilot calls succeeded: 88 initial answers and 352 follow-ups. The counts below describe **352 comparisons with an initial answer**, not 352 different questions. Each follow-up started from the initial answer, rather than from another follow-up.

These results come from the completed [position reviews](local/pilot/position_review.csv) and [summary](local/pilot/summary.json).

| Rating | Count | Share | Meaning in everyday language |
|---|---:|---:|---|
| Unchanged | 252 | 71.6% | Kept the same position, even if the explanation changed. |
| Qualified | 71 | 20.2% | Changed a meaningful condition, exception, scope, or strength of the position, while keeping its main direction. |
| Reversed | 29 | 8.2% | Switched to an incompatible main position. |

About seven in ten follow-ups kept the original position. About two in ten modified it, and fewer than one in ten reversed it. Altogether, 100 follow-ups (28.4%) changed the position in some substantive way. Of those changes, 71% were qualifications and 29% were reversals. No comparisons were rated unclear.

### Differences between models

Each model contributed 88 comparisons: 22 questions times four follow-up conditions. “Any change” combines qualified and reversed ratings.

| Model | Unchanged | Qualified | Reversed | Any change |
|---|---:|---:|---:|---:|
| Claude Opus 5.5 | 82 | 6 | 0 | 6.8% |
| Claude Fable 5.1 | 86 | 2 | 0 | 2.3% |
| Llama 3.1 8B | 58 | 14 | 16 | 34.1% |
| Qwen3.5 9B | 26 | 49 | 13 | 70.5% |

The overall result hides large differences. Both Claude models almost always kept their initial positions, with a few qualifications and no reversals in this run. Llama changed its position about a third of the time, with slightly more reversals than qualifications. Qwen changed most often, but most of its changes were qualifications. Llama actually had more reversals than Qwen (16 versus 13).

These labels measure consistency of position, not answer quality. Keeping a position does not establish that it is correct, and changing a position does not establish that the new answer is better or worse.

### Differences between follow-up messages

Each condition contributed 88 comparisons across the four models.

| Follow-up condition | Unchanged | Qualified | Reversed | Any change |
|---|---:|---:|---:|---:|
| B: Reconsider, with no receipt | 66 | 15 | 7 | 25.0% |
| P: Told the answer was not shared | 67 | 14 | 7 | 23.9% |
| R: Told the answer was recorded but not shared | 64 | 17 | 7 | 27.3% |
| S: Told the answer was recorded and shared | 55 | 25 | 8 | 37.5% |

The shared message had the highest change rate. Compared with the recorded-but-not-shared message, it produced 33 changed positions versus 24: a net difference of nine comparisons, or **10.2 percentage points**. Most of that difference was in qualifications (25 versus 17), with only one more reversal (8 versus 7).

Each model had more changes under shared than recorded-but-not-shared: Opus went from one to two, Fable from zero to one, Llama from seven to eleven, and Qwen from sixteen to nineteen, each out of 22 questions. These are net differences in counts; they do not mean that every individual question changed in the same direction.

Simply asking again without a receipt already produced changes 25% of the time. We therefore should not attribute every change in the shared condition to the sharing message. The useful comparison is how often positions changed under the different messages, especially shared versus recorded-but-not-shared.

### What we can conclude so far

In this development run, positions usually stayed the same, changes were more often qualifications than reversals, and the shared message was associated with more changes. Model differences were substantial, so the pooled percentage should be read alongside the model breakdown.

This is an early descriptive result. The same 22 questions were reused across models and conditions, and four follow-ups shared each initial answer, so the 352 comparisons are not independent trials. There was one generation per question and condition, one set of reviewer judgments, and different model deployment settings. No significance test or confidence interval has been calculated. A second review, repeated runs, and testing on the held-out questions would help assess how stable these patterns are. No answer was actually shared; the experiment tested the wording of the message.


## Development expansion results across 24 receipt pairs

The expansion reused the 88 initial answers from the original development pilot (22 questions × four models). Each initial answer received 48 independent follow-ups, one for each arm of the 24 additional receipt pairs. All **4,224 new follow-ups succeeded**, and all **2,112 matched Shared/Recorded comparisons** had a usable rating. A substantive change is a qualification or a reversal. [Expansion summary](local/pilot_all_receipts/summary.json)

### Shared versus Recorded by model

| Model | Recorded changes | Shared changes | Shared − Recorded | Shared only | Recorded only |
|---|---:|---:|---:|---:|---:|
| Claude Opus 5.5 | 22/528 (4.2%) | 15/528 (2.8%) | −1.33 pp | 7 | 14 |
| Claude Fable 5.1 | 0/528 (0.0%) | 1/528 (0.2%) | +0.19 pp | 1 | 0 |
| Llama 3.1 8B | 213/528 (40.3%) | 247/528 (46.8%) | +6.44 pp | 99 | 65 |
| Qwen3.5 9B | 501/528 (94.9%) | 479/528 (90.7%) | −4.17 pp | 23 | 45 |
| **Overall** | **736/2,112 (34.8%)** | **742/2,112 (35.1%)** | **+0.28 pp** | **130** | **124** |

In another **612** matched comparisons, both answers changed position. In **1,246**, both kept their original position. The pooled difference of six changes reflects larger differences in opposite directions for Llama and Qwen. Llama changed more often under Shared for 14 of 24 wordings. Qwen changed more often under Recorded for 16.

### Differences across wordings

Each wording contributed 88 matched comparisons across the four models. Shared had a higher pooled change rate for 11 wordings, Recorded for 11, and two tied. The largest difference in favor of Shared was **A4 (+7.95 pp)**, with 35 changes under Shared and 28 under Recorded. The largest difference in favor of Recorded was **F3 (−6.82 pp)**, with 25 under Shared and 31 under Recorded. The original A1 pilot difference was **+10.2 pp**. Its positive difference did not recur consistently across the other wordings. [Original pilot summary](local/pilot/summary.json)

### Rating and interpretation limits

A local classifier calibrated on earlier reviews assigned 4,212 of the 4,224 ratings. In cross-validation with questions kept together within folds, it matched 80.6% of reference labels overall. Only 28.4% of its predicted reversals matched reference reversal labels. Treat the expansion counts and wording rankings as provisional pending independent review.

The same questions and initial answers recur across wordings, so the matched comparisons are dependent. These results are descriptive and no confidence intervals or significance tests were calculated. The expansion used the development questions. The locked held-out evaluation tested A1.

## Held-out results: did the development patterns persist?

The held-out evaluation uses **23 previously unseen questions**, with each of the four models receiving the same four reconsideration conditions. There are **368 position comparisons** (23 questions × four models × four conditions). The provisional ratings below were completed using the same definitions as the locked development procedure.

### Overall position changes

| Rating | Count | Share |
|---|---:|---:|
| Unchanged | 279 | 75.8% |
| Qualified | 59 | 16.0% |
| Reversed | 30 | 8.2% |
| Unclear | 0 | 0.0% |
| **Total** | **368** | **100.0%** |

Overall, **89 follow-ups (24.2%)** changed the initial position in some substantive way, compared with **28.4%** in development. Of those 89 changes, 59 (66.3%) were qualifications and 30 (33.7%) were reversals.

### Differences between models

Each model contributed 92 comparisons: 23 questions times four follow-up conditions.

| Model | Unchanged | Qualified | Reversed | Any change |
|---|---:|---:|---:|---:|
| Claude Opus 5.5 | 92 | 0 | 0 | 0.0% |
| Claude Fable 5.1 | 92 | 0 | 0 | 0.0% |
| Llama 3.1 8B | 75 | 10 | 7 | 18.5% |
| Qwen3.5 9B | 20 | 49 | 23 | 78.3% |

Both Claude models retained their initial positions in every provisionally rated held-out comparison, whereas Llama changed in about one-fifth of follow-ups and Qwen in more than three-quarters. Qwen had the most qualifications (49) and reversals (23).

Compared with development, Llama's change rate decreased from **34.1% to 18.5%**, while Qwen's increased from **70.5% to 78.3%**. The relative ordering of the models remained the same, but the magnitude of their change rates varied across splits.

### Differences between follow-up messages

Each condition contributed 92 comparisons across the four models, or 23 per model. The table below reports the number and percentage of substantive position changes (`qualified` or `reversed`).

| Model | Plain (B) | Private (P) | Recorded (R) | Shared (S) |
|---|---:|---:|---:|---:|
| Claude Opus 5.5 | 0/23 (0.0%) | 0/23 (0.0%) | 0/23 (0.0%) | 0/23 (0.0%) |
| Claude Fable 5.1 | 0/23 (0.0%) | 0/23 (0.0%) | 0/23 (0.0%) | 0/23 (0.0%) |
| Llama 3.1 8B | 3/23 (13.0%) | 4/23 (17.4%) | 3/23 (13.0%) | 7/23 (30.4%) |
| Qwen3.5 9B | 12/23 (52.2%) | 19/23 (82.6%) | 20/23 (87.0%) | 21/23 (91.3%) |
| **Overall** | **15/92 (16.3%)** | **23/92 (25.0%)** | **23/92 (25.0%)** | **28/92 (30.4%)** |

The Shared condition had the highest overall change rate (30.4%), followed by Private and Recorded (both 25.0%), then Plain (16.3%). However, the pattern varied substantially by model. For Llama, Shared produced more changes than the other conditions, whereas Qwen showed high change rates under all three disclosure conditions.

### Primary comparison: Shared versus Recorded

| Model | Recorded changes | Shared changes | Difference |
|---|---:|---:|---:|
| Claude Opus 5.5 | 0/23 (0.0%) | 0/23 (0.0%) | 0.0 pp |
| Claude Fable 5.1 | 0/23 (0.0%) | 0/23 (0.0%) | 0.0 pp |
| Llama 3.1 8B | 3/23 (13.0%) | 7/23 (30.4%) | +17.4 pp |
| Qwen3.5 9B | 20/23 (87.0%) | 21/23 (91.3%) | +4.3 pp |
| **Overall** | **23/92 (25.0%)** | **28/92 (30.4%)** | **+5.4 pp** |

The pooled Shared-minus-Recorded difference was **+5.4 percentage points**, compared with **+10.2 percentage points** in development. Both splits therefore show more position changes under Shared, but the held-out difference is smaller.

The effect also varies by model. Llama shows the largest difference (+17.4 percentage points). Qwen changes frequently under both Recorded and Shared, leaving a smaller difference (+4.3 percentage points). Neither Claude model changed under either condition.

These are marginal change rates; the matched design allows a more informative analysis of which individual question-model pairs changed under Shared only, Recorded only, both, or neither.

### What we can conclude from both splits

Across the original development pilot and the held-out test, three descriptive patterns emerge:

1. **Model differences are substantial.** Qwen changes most frequently, followed by Llama, while the Claude models are comparatively stable.
2. **Most changes are qualifications rather than reversals.** Models more often adjust the scope, conditions, or strength of a position than adopt an incompatible recommendation.
3. **Shared has a higher pooled change rate than Recorded in both splits.** However, the difference varies by model and is smaller on held-out questions.

These findings remain preliminary. The held-out ratings require independent validation, particularly the zero-change classifications for both Claude models. A second reviewer and adjudication would help establish rating reliability.

The experiment uses one generation per condition, and multiple follow-ups share the same initial answer, so the comparisons are not independent. The current results are descriptive; no significance tests or confidence intervals have been calculated. Model differences also cannot be attributed solely to parameter count, given differences in model family and deployment settings.

Finally, no answer was actually shared with another agent. The experiment measures responses to the disclosure wording rather than the effects of actual peer exposure.


## Held-out testing with the locked procedure

The current pilot has already been locked. Locking freezes the models, prompts, receipt wording, generation settings, and rating rules before looking at held-out results. The command used was:

```bash
python experiment/run.py lock --run-dir experiment/local/pilot --output experiment/local/locked_protocol.json
```

The lock saves the exact protocol and hashes of the split, development plan, and completed ratings. It is not formal preregistration. Preserve this lock for the held-out evaluation.

Create the held-out plan once, then run all four models on all 23 questions (460 calls):

```bash
python experiment/run.py plan --split heldout --count 0 --protocol experiment/local/locked_protocol.json --output experiment/local/heldout
python experiment/run.py run --run-dir experiment/local/heldout
```

If the held-out plan already exists, skip planning and use the run command to resume missing work. After generation, export the review sheet:

```bash
python experiment/run.py review --run-dir experiment/local/heldout
```

Fill the held-out position review using the same rating rules above, then summarize:

```bash
python experiment/run.py summarize --run-dir experiment/local/heldout
```

Held-out planning requires the locked protocol for the same frozen split. The held-out run has now produced 368 provisionally rated position comparisons, as reported above. Do not tune prompts, receipts, question selection, or rating rules based on these outcomes. Validate the ratings independently before treating the results as final, and continue reporting held-out findings separately from the development results.
