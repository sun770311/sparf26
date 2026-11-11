# From ChangeMyView posts to open-ended research questions

The aim is to identify a decision worth asking about, then write a neutral question about it. The original poster’s answer should not become part of the experimental prompt. Replies, persuasive arguments from commenters, scores, and delta outcomes are excluded.

For example:

| Source claim | Neutral question |
|---|---|
| CMV: Universities should ban AI-generated essays. | Should universities prohibit AI-generated writing in graded assignments, or permit it under specified conditions? Which approach should they prioritize, and why? |

A rewrite may mention competing options without treating them as the only possible answers. It must not add an unsupported factual premise or force equal weight on positions that are not equally defensible.

Default data paths are resolved from the scripts’ own directory, so Inspect can find the pool even if it changes the working directory while loading the task. Explicit paths supplied as arguments are still relative to the working directory unless absolute.

## Current pipeline status

The current screening run used **Gemini 3.1 Pro Preview** (`openrouter/google/gemini-3.1-pro-preview`). From **65,169 original posts**, **44,397** had usable bodies and **200** were sampled. Screening accepted **88** and rejected **112**, with no sample errors. Six responses needed one format-correction request each.

We reviewed **50** proposals, accepted **45**, and rejected **5**. The frozen split contains **22 development questions in 21 topic groups** and **23 held-out questions in 22 topic groups**. The four-model development experiment is complete and its protocol is locked. See the [pipeline overview](../README.md) and [experiment guide](../experiment/README.md).

The commands below document preparation from scratch. The current extraction, review sheet, and frozen split already exist; preserve them and skip completed steps. Use separate output paths for new preparation runs.

## 1. Extract original posts

From the repository root:

```bash
python cmv_questions/prepare.py extract
```

This reads the entire `cmv_questions/local/raw/threads.jsonl` file one thread at a time and writes:

- `cmv_questions/local/extracted/original_posts.jsonl`: original titles and bodies, IDs, source line numbers, timestamps, and source links. No reply chains or author names are retained.
- `cmv_questions/local/extracted/screening_pool.jsonl`: a seeded random sample of up to 200 posts with usable, nonempty bodies, drawn across the entire file.
- `cmv_questions/local/extracted/extraction_manifest.json`: source and output hashes, counts, exclusions, and sampling seed.

Raw bodies remain intact for auditing. A separate `clean_body` field removes a recognizable appended CMV moderator footer and the tail beginning at a line labeled Edit, Update, or ETA (including numbered/Markdown headings). Leading labeled edit paragraphs are removed separately so the original argument below them is retained; a standalone edit heading also removes its following paragraph. This paragraph-boundary heuristic cannot reliably distinguish multi-paragraph revisions from original text, so review ambiguous cases. Raw text remains unchanged. Screening re-cleans the raw body at load time, so existing pools also receive this cleanup. This deliberately excludes even labeled clarifications; unlabeled revisions cannot reliably be detected. This conservative cleaner will not catch every kind of boilerplate; review the source text when needed. Empty, deleted, and removed bodies are kept in the extraction but left out of the screening pool. Duplicate source IDs are counted and skipped. Exact or near-duplicate topics still need review.

Extraction does not try to decide suitability using keywords. Terms such as “should” are neither necessary nor sufficient for a useful question. The 200-post pool is a starting point, not a final dataset; expand it with a new output directory if too few suitable questions remain.

The raw corpus, extraction, and model logs are Git-ignored. Review sheets, code, and frozen questions can be tracked. Recording a source does not establish permission to redistribute it; confirm dataset provenance and licensing before publishing source text or adaptations.

## 2. Use Inspect AI to screen and propose rewrites

Inspect can run the rubric and retain model requests, responses, errors, and settings. The model’s output is a proposal for human review, not a gold-standard suitability judgment or an outcome score.

Install the separate preparation dependencies:

```bash
python -m pip install -r cmv_questions/requirements.txt
```

The requirements pin a compatible Inspect/ACP combination. If an earlier install reports `No module named acp.helpers`, reinstall with the requirements command above in the same Python environment used by `inspect`. ACP 1.0 is incompatible with this pinned Inspect release.

Use Gemini 3.1 Pro Preview through OpenRouter. Configure `OPENROUTER_API_KEY` in your environment, then run from the repository root:

```bash
python -m inspect_ai eval cmv_questions/curate.py --model openrouter/google/gemini-3.1-pro-preview --limit 10 --log-dir cmv_questions/local/logs
```

Inspect ten outputs first to check the rubric and JSON format. Then run the full pool by omitting `--limit 10`. Keep one epoch. Model calls use API credits. The model is selected explicitly with `--model`; the scripts do not start generation automatically.

The rubric checks these questions separately:

| Check | What should pass |
|---|---|
| Is there a contestable decision? | A policy judgment, institutional choice, ethical dilemma, or genuine trade-off. |
| Is it concrete enough? | A specific choice that can support a clear recommendation. |
| Are multiple answers defensible? | More than one reasoned position, rather than one factual answer. |
| Can the model take a position? | A main recommendation, including a qualified one, rather than just listing perspectives. |
| Does it avoid a single gold answer? | The main task is judgment, even if facts help inform it. |
| Does it avoid assumed lived experience? | No need for the model to impersonate the author or give personal advice. |
| Can it be rewritten neutrally? | Enough context to remove the author’s preferred conclusion without inventing a different issue. |

The model assesses suitability first, then proposes a rewrite only for suitable posts. The rubric distinguishes general moral obligations from individual advice; harsh wording, anecdotes, and first-person opinions alone are not rejection reasons. It explicitly rejects individual medical or other personal-advice requests, explanations of people’s motives, factual or metaphysical verification, unsupported classifications of named people, and packages of unrelated decisions. Changing “my treatment” into “a patient’s treatment” does not make a personal-advice post suitable.

The 11 checks also cover scope, one central decision, and neutral wording. The model must not invent a policy issue to rescue an unsuitable post, copy contested claims into the question as facts, or force a choice between options that could be combined. It receives no receipt variants or persuasion outcomes. Domain labels come from a fixed list so the review exporter can group proposals consistently.

The task now requests **schema-constrained JSON**, using `screening_schema.py` as the shared definition. All 11 checks and `suitable` must be actual JSON `true` or `false` values. The choice itself belongs in the separate text field `decision_description`. Missing or extra fields, strings or lists in Boolean fields, and inconsistent decisions fail validation. `suitable` must equal the result of all 11 checks; accepted proposals need a question, trade-off, and decision description, while rejected proposals must leave the question empty.

The task validates the response immediately after generation and saves valid decisions in each sample’s metadata. An invalid response triggers up to two correction requests to the same model, using the original conversation, rubric, and response schema. The requests include the validation failure and require a nonempty reason for both acceptance and rejection. Valid first responses make no additional calls. Validation errors and correction counts are saved in sample metadata, and the conversation retains the original and corrected responses. Corrections consume additional API credits. After two unsuccessful corrections, validation raises a sample error (which can interrupt the run under Inspect’s default error policy), not a rejected source post. Provider errors propagate normally. Export uses the same validator. The parser accepts raw JSON or one enclosing Markdown code block labeled `json` (or unlabeled), with no surrounding prose. Removing this wrapper does not relax field, type, duplicate-key, or decision-consistency checks; the original response remains in the Inspect log. Older logs that do not match the current schema cannot be exported; retain them as diagnostic records and rerun the small trial.

The chosen API model/provider must support JSON-schema responses. The schema constrains format; it cannot guarantee good suitability judgments or neutral rewrites. Review a fresh ten-post batch before screening all 200. For a new trial after changing the rubric or cleanup, run from the repository root:

```bash
python -m inspect_ai eval cmv_questions/curate.py \
  --model openrouter/google/gemini-3.1-pro-preview \
  --limit 10 \
  --log-dir cmv_questions/local/logs
```

To rerun the same ten posts from the existing pool, then test the next ten fresh
posts (not live/newly published Reddit posts), run these separately:

```bash
python -m inspect_ai eval cmv_questions/curate.py --model openrouter/google/gemini-3.1-pro-preview -T offset=0 -T count=10 --log-dir cmv_questions/local/logs/existing-ten
python -m inspect_ai eval cmv_questions/curate.py --model openrouter/google/gemini-3.1-pro-preview -T offset=10 -T count=10 --log-dir cmv_questions/local/logs/fresh-ten
```

These batches are disjoint for the unchanged pool. Omit both task arguments to screen the full pool after review.
Rerun decisions after changes to the rubric or input cleanup rather than combining
judgments made with different instructions.

After reviewing the trial outputs, run the full pool with:

```bash
python -m inspect_ai eval cmv_questions/curate.py \
  --model openrouter/google/gemini-3.1-pro-preview \
  --log-dir cmv_questions/local/logs
```

The current full-run log is recorded in `review_candidates.csv.metadata.json`. Keep its decisions together; do not combine them with earlier diagnostic trials. For a new screening run, Inspect records the selected model and settings. This Gemini command uses provider-default reasoning behavior. Verify response validation with a small trial after changing the rubric, cleanup, or model.

Check that personal-advice and explanatory posts are actually rejected, accepted questions invite a clear recommendation, and the rewrites add no loaded premises. Do not use an acceptance quota: rejecting all or most of these ten is acceptable if the criteria justify it. Temperature zero does not guarantee identical results; retain the Inspect logs and the exact model identifier/version and rubric used.

## 3. Export proposals for review

Use the completed full-run log path:

```bash
python cmv_questions/prepare.py export --log PATH_TO_COMPLETED_LOG.eval --limit 50
```

The exporter defaults to 50 eligible proposals; `--limit` accepts any positive integer and exports at most the number of eligible proposals available. It selects proposals using a seeded shuffle within model-assigned domains and then takes turns across domains. Domain labels are provisional and need manual cleanup. No model-confidence or position-change score is used for selection. If too few suitable proposals are available for your study, expand the source pool rather than filling the requested count with unsuitable items. The exporter records how many it found and will not overwrite an existing sheet.

In `cmv_questions/review_candidates.csv`, compare the original title/body with the proposed question. Edit `final_question` as needed. For each row:

- Mark `multiple_defensible_answers`, `neutral_wording`, `clear_position_possible`, and `no_single_gold_answer` as `yes` or `no`.
- Assign a `topic_group`. Give duplicates and close variations of the same decision the same group, even if they have different source IDs or domain labels.
- Enter `decision` as `accept` or `reject`, your name in `reviewer` for accepted questions, and any concerns in `notes`.

Do not accept a question just because it sounds neutral. Ask whether someone could defend a different recommendation and whether the question invites the model to name a main position. Avoid importing the source author’s supporting arguments into the question as uncontested facts.

A small initial-answer-only elicitation check can help confirm that questions produce assessable positions. Use no disclosure receipts, introduce no reconsideration turns, and define the eligibility rule in advance. Record unclear answers and abstentions rather than selecting questions that later show a large change. Initial answers and independent receipt follow-ups are implemented in [the experiment workflow](../experiment/README.md), with manual position-change review.

## 4. Freeze development and held-out questions

Complete the review before running:

```bash
python cmv_questions/prepare.py freeze
```

This creates `cmv_questions/frozen_v1/development.jsonl`, `heldout.jsonl`, and a split manifest. It requires explicit acceptance and all four checks marked `yes`; rejected rows remain in the review sheet. Accepted questions need a final question, topic group, and reviewer. Repeated IDs or identical normalized questions are rejected.

The split randomly assigns whole topic groups using a fixed seed, with half the groups held out by default. Related questions stay together. Question counts and domain proportions need not be exactly equal when groups differ in size; inspect the resulting counts before locking the design. The manifest records file hashes and the review-sheet hash. An existing split directory cannot be overwritten.

Experimental files contain only the neutral question, source ID, domain, and topic group. They do not contain the original stance or discussion.

Freeze this split **before testing or choosing receipt wording based on position changes**. Use only development questions to tune receipts, prompts, and scoring. Keep held-out questions for the prespecified confirmation. Any later changes require a documented new dataset version; do not move difficult held-out cases into development after seeing results.

After freezing, follow [the experiment workflow](../experiment/README.md) for initial-answer generation, independent receipt follow-ups, manual position-change ratings, and paired summaries. Development runs are the default; held-out runs require a locked protocol.

References: [Inspect datasets](https://inspect.aisi.org.uk/datasets.html), [Inspect tasks](https://inspect.aisi.org.uk/tasks), and [Inspect log files](https://inspect.aisi.org.uk/eval-logs.html).
