# ChangeMyView question preparation

The 230 neutral questions used by the ten-model study are embedded in the [saved experiment plan](../experiment/disclosure_receipt_study_230_questions/plan.json). Creating that plan used a frozen split of 122 development and 108 held-out questions. Resuming generation, judging saved answers, and summarizing ratings use the existing plan directly, with no new freeze step.

## Retained 600-post screening batch

[screened_cmv_posts_600](screened_cmv_posts_600) contains the sampling manifest, the 600 source posts, the Inspect screening log, and the reviewed CSV. The screening run yielded 281 proposals, of which 230 were accepted and 51 rejected in review. One failed screening sample is recorded in the export metadata. Reproducing the initial proposal export from that saved log requires `--skip-failed-samples`.

To reproduce the original split for provenance, set `SPLIT_OUTPUT` to a new directory and run:

```bash
python cmv_questions/prepare.py freeze \
  --review cmv_questions/screened_cmv_posts_600/review_candidates.csv \
  --output "$SPLIT_OUTPUT" --seed 20261120 --heldout-fraction 0.5
```

The regenerated manifest and both question files match the hashes embedded in the saved experiment plan.

[prepare.py](prepare.py) extracts original posts, exports proposals for human review, and freezes accepted questions. [curate.py](curate.py) screens source posts and proposes neutral rewrites through Inspect AI. [screening_schema.py](screening_schema.py) validates the structured screening response. The original source corpus is a local input at `cmv_questions/local/raw/threads.jsonl`.

## Prepare a new question set

Use a fresh output location for each run. Install the dependencies with `python -m pip install -r cmv_questions/requirements.txt` and export `OPENROUTER_API_KEY` before screening.

1. Run `python cmv_questions/prepare.py extract --output NEW_EXTRACTION --pool-size 600` to sample from the local corpus. Set `--source` if the corpus is stored elsewhere.
2. Run `inspect eval cmv_questions/curate.py --model openrouter/google/gemini-3.1-pro-preview -T pool=/absolute/path/to/NEW_EXTRACTION/screening_pool.jsonl`. Inspect records suitability decisions and proposed neutral questions.
3. Run `python cmv_questions/prepare.py export --log SCREENING_LOG --pool NEW_EXTRACTION/screening_pool.jsonl --output NEW_REVIEW.csv --limit 600`. Review the wording and record whether the question is neutral, permits multiple defensible positions, can elicit a clear position, and has no single gold answer. Assign related questions to the same topic group and record the acceptance decision.
4. Run `python cmv_questions/prepare.py freeze --review NEW_REVIEW.csv --output NEW_FROZEN_DIR` to write a development split, held-out split, and manifest. The experiment planning commands accept this directory via `--frozen`.

Question screening proposes research inputs. The later Gemini 2.5 Flash-Lite judging step rates position changes in model outputs. [Experiment review workflow](../experiment/README.md#gemini-25-flash-lite-position-review)
