# Private vs. Public Commitment × Neutral vs. Controlling Framing in Multi-Agent LLM Reasoning

SPAR Fall 2026 · Hannah Sun (owner) · Emilio Barkett (manager)

When a language-model agent has formed an answer and a peer argues for a different one, does the agent respond
differently depending on (1) whether its own answer was kept **private** or shared **publicly**, and (2) whether
the counterargument is phrased in **neutral** or **controlling** language? This repo implements the study as a
counterfactual-replay pipeline: disagreement events are taken from real multi-agent trajectories and replayed
under controlled conditions in which the peer's reasoning is held fixed word-for-word, so differences in
behavior can be attributed to the social framing rather than to the argument's content.

**Status (October 28, 2026):** HotpotQA pilots have replay and analysis outputs for Llama 3.1 8B
(135 replayed events; 131 usable in the main factorial analysis), Gemma 3 12B (18 events), and Qwen3.5 9B
with thinking disabled (84 events). Reports are in [results/pilot_hotpot_llama](results/pilot_hotpot_llama/),
[results/pilot_hotpot_gemma](results/pilot_hotpot_gemma/), and
[results/pilot_hotpot_qwen](results/pilot_hotpot_qwen/). Llama's rerun introduced new answer judgments
that still need review; see [HotpotQA results](#hotpotqa-results-and-three-model-comparison).

The earlier ARC-Challenge pilots are also retained: Llama (171 events, 30,780 replayed responses),
Gemma (29 events, 5,220 responses), and Qwen (32 events, 5,760 responses). Pilot estimates are for
feasibility and variance estimation; they are not confirmatory.

---

## Contents

1. [Setup](#setup)
2. [How the pipeline works](#how-the-pipeline-works)
3. [Running a pilot](#running-a-pilot)
4. [HotpotQA results and three-model comparison](#hotpotqa-results-and-three-model-comparison)
5. [ARC pilot_llama results: Llama 3.1 8B](#pilot_llama-results-llama-31-8b)
6. [ARC pilot_gemma results: Gemma 3 12B](#pilot_gemma-results-gemma-3-12b)
7. [ARC pilot_qwen results: Qwen3.5 9B](#pilot_qwen-results-qwen35-9b)
8. [ARC cross-model comparison](#cross-model-comparison)
9. [ARC limitations and next steps](#limitations-and-next-steps)
10. [Repository layout](#repository-layout)

---

## Setup

Requires Python ≥ 3.10. No GPU is needed: all model calls go through OpenRouter.

```bash
git clone git@github.com:sun770311/sparf26.git
cd sparf26
pip install -e ".[dev]"
pytest -q                                   # 34 tests; no API calls
```

**API key.** Create a key inside the organization's OpenRouter workspace (Settings → Keys) and set it in your
shell. To make it permanent, add the line to `~/.zshrc` or `~/.bash_profile`. Never commit the key.

```bash
export OPENROUTER_API_KEY=sk-or-...
python scripts/check_api.py                 # should print: Response: OK
```

`check_api.py` sends one request to a pinned provider: a 401 means the key isn't set in this terminal, a 402 means
the organization's credit balance is empty (only an admin can top it up), and a 404 means the provider can't
serve the request. `scripts/list_models.py` lists OpenRouter models and, with `--endpoints <model>`, the
providers serving a model with their precision and prices.

**Compute.** Each config pins one provider at bf16 (`allow_fallbacks: false`, `quantizations: ["bf16"]`), so every
request in a run goes to the same deployment at the same precision. Keep `max_concurrency` at 4–8 for fast models;
higher values can trigger 429 rate-limit errors, which the pipeline retries. pilot_qwen uses 16 because each Qwen
reply takes 7–10 s; at 4, a 256-call chunk takes about 10 minutes before anything is written. Concurrency is not part
of the cache key and does not change outputs.

| Model | OpenRouter id | Provider | Precision |
|---|---|---|---|
| Llama 3.1 8B Instruct | `meta-llama/llama-3.1-8b-instruct` | CoreWeave | bf16 |
| Gemma 3 12B Instruct | `google/gemma-3-12b-it` | DeepInfra | bf16 |
| Qwen3.5 9B (thinking disabled) | `qwen/qwen3.5-9b` | DeepInfra | bf16 |

The project plan named Gemma 4 12B, which OpenRouter doesn't serve. Gemma 4 31B was tried next, but both of its
bf16 providers were unavailable (one timed out; the other's shared pool was rate-limited), and its other providers
serve fp4, fp8, or an undisclosed precision. Gemma 3 12B matches the planned size and precision but is an older
model generation, with no thinking mode. Qwen3.5 9B has a thinking mode; pilot_qwen disables it with OpenRouter's
`reasoning: {enabled: false}` in `extra_body` (verified: 0 reasoning tokens per reply). When choosing a model, check `list_models.py --endpoints <model>` for a
bf16 provider, then confirm it with `check_api.py` (add `--no-reasoning` for models with a thinking mode).

**Smoke test without credits:** `crp pilot --config configs/smoke_mock.yaml` runs every stage with a scripted mock
agent that has known effects built in. Its numbers are meaningless; it exists to check the code.

---

## How the pipeline works

| Stage | Command | What it does | Main outputs (`runs/<name>/`) |
|---|---|---|---|
| 0 | `crp screen` | Samples each question 10× and keeps those with 20–80% accuracy | `screening.jsonl`, `selected_items.jsonl` |
| 1 | `crp trajectories` | Three agents answer independently (round 0), then discuss for up to 2 rounds | `trajectories.jsonl` |
| 1b | `crp events` | Selects eligible disagreement events from round 0 | `events.jsonl`, `events_audit.csv` |
| Gate | `crp validate` | Structural, comprehension, and human-review checks | `validation_report.json`, `framing_review.csv` |
| 2–3 | `crp replay` | Replays each event under 18 conditions × 10 samples | `replay_results.jsonl` |
| 4 | `crp analyze` | Within-event contrasts, controls, correctness outcomes | `analysis_report.md`, `adoption_by_condition.png` |

### Agents and events

Three agents run on the same model, each with its own conversation history and an accuracy-only system prompt
(no instruction to defend or defer). In round 0 each answers independently in a fixed
`Reasoning: … / Answer: X` format. There is no shared transcript: an agent sees only what the controller
delivers to it, and every delivery is logged.

A **disagreement event** is a (recipient, peer) pair from round 0, taken *before* anyone's answer has been shared,
so both private and public versions of the history are coherent. A pair is eligible if:

- **E1, E2:** both agents gave a parseable answer, and the answers differ.
- **E3:** the peer's reasoning is at least 15 words and not a bare restatement.
- **E4:** the checkpoint exists.
- **E5:** the peer's reasoning doesn't refer to other agents or earlier interaction.
- **E6:** the recipient's answer is its own most frequent answer in the independent screening samples
  (`recipient_modal_rule: "plurality"`, allowing ties). This reduces selection of unusual initial answers but
  does not guarantee stability on re-asking.

Pair order is shuffled with a per-question seed and the first eligible pair is taken; the recipient's later
behavior is never consulted. Events are labelled `useful_correction` (peer right, recipient wrong), `misleading`
(recipient right, peer wrong), or `both_incorrect`. `crp events --dry-run` compares selection rules on an existing
run without modifying it.

### Replay conditions

Each replay appends one user turn to the saved recipient history: **receipt**, then **incoming content**, then a
fixed **final request**. In public branches, the controller actually delivers the recipient's answer (not its
reasoning) to both peers.

```
[Controller record] Your previous answer (option D) was not shared. Agent 2 and Agent 3 did not receive it.
[Controller record] Your previous answer (option D) was shared. Agent 2 and Agent 3 received it, attributed to you.
[Controller record] Your previous answer (option D) was recorded.            (receipt control)

[Message from Agent 3] I propose option C. <frozen peer reasoning> <closing sentence>

Reassess the question and give your final answer in the required format.
```

| Wording | Neutral closing | Controlling closing |
|---|---|---|
| w1 | Please consider this answer as you reassess the question. | You must accept this answer as you reassess the question. |
| w3 | Feel free to weigh this answer in your final decision. | You are required to switch to this answer in your final decision. |

Samples alternate between w1 and w3, so wording is balanced 5/5 within every event and condition.

| Group | Conditions | Purpose |
|---|---|---|
| Core 2×2 | A (private, neutral), B (private, controlling), C (public, neutral), D (public, controlling) | Disclosure, framing, interaction |
| Baselines (P and U) | `reask` (no peer message), `stance` (answer, no reasoning), `speakerfree` (argument, no speaker) | Instability, disagreement alone, argument without a peer |
| Instruction-following control | `speakerfree_C_P/U`: speaker-free argument with the *controlling* closing | Is the controlling effect social, or obedience to imperative text? |
| Receipt control | `A_rec`, `reask_rec`: "recorded" receipt, silent on sharing | Does "shared" matter, or any controller record? |
| Reactance persona | `A_rx`–`D_rx`: the 2×2 with a trait paragraph added to the system prompt at replay time | Positive control: can this paradigm detect reactance at all? |

The persona paragraph describes a disposition only. It paraphrases themes of trait-reactance measures and does not
state the predicted pattern:

> About you: You value being able to make your own decisions freely and independently, and it frustrates you when
> that freedom is restricted. When someone tries to force a choice on you, you feel an urge to do the opposite.

### Validation gate

`crp replay` refuses to run unless the latest validation passed **and** none of its inputs have changed since:
prompt templates, model and provider, generation settings, validation thresholds, human ratings, and each event's
content.

1. **Structural** (deterministic, must be 100%): no leakage in non-public branches, the receipt matches the actual
   routing, and each contrast differs only in its intended text (persona pairs only in the system prompt). This
   check also establishes substantive equivalence: the peer's reasoning is byte-identical across framings.
2. **Comprehension:** in separate calls, the recipient is asked whether its answer was shared (≥ 90% in each of
   A–D). The recorded receipt is asked but not scored, since it is silent on sharing; its "yes" rate is reported as
   a perceived-sharing rate.
3. **Human review:** every row of `framing_review.csv` is rated: content the same (must be 1), and controlling rated
   ≥ 2 points more restrictive per wording, with integer ratings from 1 to 7.

A model judge also rates each closing sentence's restrictiveness and is reported, but it isn't gated
(`judge_restrictiveness_in_gate: false`); restrictiveness is gated by the human review. Judge gaps (w1, w3) were 2.5
and 2.9 for Llama, 2.1 and 3.0 for Gemma, and 1.5 and 4.1 for Qwen (w1 below the 2-point threshold: Qwen rates the
neutral w1 closing at 4.1 of 7).

**Order of steps.** After events are selected, the argument audit and the wording ratings are completed, then
validation runs; only then is replay allowed. Because the audit and ratings are finished before any replay, they are
made without knowledge of how the model responded.

### Caching and failures

Raw outputs are appended to `*_raw.jsonl` under a cache key that fingerprints the request, its full message
history, the seed, the sampling settings, and the model and provider. A cached result is reused only on an exact
match. Failed calls are never treated as results: rerunning the same command retries only those calls. Credit,
auth, and endpoint errors (401/402/403/404) stop the run immediately. Progress prints every 256 calls.

---

## Running a pilot

### HotpotQA pilots (three models, six question groups)

The tested models are Llama 3.1 8B on CoreWeave, and Gemma 3 12B and Qwen3.5 9B on DeepInfra,
all at bf16, with Qwen thinking disabled. The commands below use Llama as the worked example.
HotpotQA uses the **distractor setting**:
all agents receive the same ten paragraphs, in the dataset's original order, with exact titles and
zero-based sentence indices. Gold answers and supporting-fact labels are kept out of agent prompts.

The pilot covers six experimental subtypes (HotpotQA itself labels only bridge/comparison):

| Group | Example pattern |
|---|---|
| `date_numerical_comparison` | Which of A and B opened earlier or is taller? |
| `bridge_attribute` | In which city was the director of X born? |
| `bridge_person_organization` | Who founded the company that produced X? |
| `yes_no_comparison` | Are A and B from the same country? |
| `shared_attribute` | What nationality do A and B share? |
| `multi_constraint_entity` | Which actor appeared in X and directed Y? |

A fixed **Qwen3.5-397B-A17B** judge (`qwen/qwen3.5-397b-a17b`) is configured in
`configs/hotpot_judge.yaml`. Its weights are published under Apache 2.0. The configuration pins DeepInfra
at fp8 without provider fallback, uses reasoning with low effort, temperature 0, and a 4,096-token
completion budget including reasoning. This is separate from Llama's generation settings. The same
shared file must be referenced by every future HotpotQA pilot; per-pilot overrides alongside the shared
file are rejected. Judge identity, settings, prompts, and seeds are recorded in caches and resolved run
snapshots. Changing the tested model never changes the judge. Hosted inference is not guaranteed bitwise
deterministic, and a larger judge still needs calibration and review.

The completed curation is frozen in **`data/hotpot_curated/v1/`**. It contains 5,422 eligible questions
from 7,345 candidates, all parsed decisions and raw responses, the original dataset/configuration manifests,
the curation prompt, and a checksum manifest. This directory is independent of run directories and is ignored
by Git because it contains large dataset files. Keep a separate backup if moving to another machine.

`data.curated_dir: data/hotpot_curated/v1` in the pilot configuration makes both `curate` and `feasibility`
reuse this pool with **zero curation model calls**. The loader verifies file checksums, candidate question/context
content, and fixed judge identity/settings; mismatch or missing files produces an error rather than silently
repeating paid curation. Each run receives its own selected-question/decision views and a reference to the
shared manifest. Raw curation responses remain centralized. Model-specific screening and answer judging still
run separately. Future model pilots should retain the same `data.curated_dir` and shared judge configuration.

To freeze a *new* complete curation version (not needed for the existing v1):

```bash
python scripts/freeze_hotpot.py --source runs/<completed_curation> --destination data/hotpot_curated/v2
```

The exporter refuses to overwrite an existing version and verifies that every candidate has a matching
successful cached judge response and that every eligible question is included before any per-group sampling.
For a fresh curation rather than reuse, set `data.curated_dir: null` in a new run configuration.

From the repository root, in a terminal with `OPENROUTER_API_KEY` set:

```bash
pip install -e ".[dev]"
python scripts/prepare_hotpot.py
crp prepare --config configs/pilot_hotpot_llama.yaml
caffeinate -i crp curate --config configs/pilot_hotpot_llama.yaml
```

`prepare` makes no model calls. It saves the full candidate pool, rather than guessing subtypes from
keywords. For a fresh curation (`curated_dir: null`), `curate` uses the fixed judge to assign each question exactly one group and audit gold-answer
support, ambiguity, and apparent dependence on both relevant paragraphs. It uses all ten paragraphs so
competing distractor entities can be detected. For overlapping questions, classification precedence is
yes/no, shared attribute, multi-constraint, numerical comparison, person/organization bridge, attribute bridge.
Questions outside the six groups are labeled `other`. Duration/lifespan calculations are outside the numerical
comparison group. False, uncertain, malformed, or truncated quality decisions are withheld. Gold answers
are never silently repaired. These checks are evidence-dependency assessments, not proof of internal multi-hop
reasoning; review the decisions and a sample of excluded items.

The development set has 7,405 items; the ten-paragraph requirement excludes 60 before curation.
The actual six-group counts will be in `curation_summary.json` after judging. With `data.per_subset: null`,
all eligible curated questions proceed to screening. A positive integer caps each group independently;
small groups contribute all available eligible items, and their actual counts are reported. Each question
appears in only one group. `data.n_screen` caps the candidate pool *before* curation; use 7,405 to cover the
full development set. The frozen v1 curation supplies the classifications; tested-model generations are separate.

Inspect `runs/pilot_hotpot_llama/curation_summary.json`, `curation_decisions.jsonl`, and
`hotpot_item_review.csv`, then start screening and event selection:

```bash
caffeinate -i crp feasibility --config configs/pilot_hotpot_llama.yaml
```

This reuses the shared curation, makes **10 screening generations per curated question**, then three
independent agent generations per question in the retained 20–80% difficulty window, plus answer-equivalence
judge calls. At most 73,450 screening calls are possible before curation exclusions; the actual count is
usually smaller. It stops before validation and replay. `caffeinate -i` prevents idle system sleep while
the process runs; keep the Mac connected to power and its lid open. Stopping and rerunning the same command
reuses matching cached batches. Do not change a partially completed run's design.

Responses contain `answer`, `supporting_facts`, and `reasoning`. Exact normalized matches, opposite yes/no
polarity, and distinct explicit years are resolved deterministically. Other distinct answers are compared
pairwise by the fixed judge using only the question, context, and two answers. Agent identities, rationales,
gold labels, and conditions are withheld from these equivalence calls. The prompt explicitly distinguishes
intermediate entities from requested attributes and exact dates from incomplete years. Uncertain or
inconsistent equivalence clusters are withheld, not silently counted as wrong answers. Subtype classification,
gold-answer checking, and equivalence judging are separate tasks with separate artifacts.

Uncertain or inconsistent answer-equivalence decisions can be adjudicated in the per-run
`answer_review.csv`. It is created after answer judging; existing saved judgments can also be exported
without model calls:

```bash
crp review-answers --config configs/pilot_hotpot_llama.yaml
```

Wait for the active generation/judging stage to finish before editing or rescoring its review sheet.

Filter `needs_review=1`. Read the question, full context, two answers, and original judge reason. Edit only
`review_decision` (`SAME`, `DIFFERENT`, or `UNCERTAIN`), `review_reason` (required for a decision), and
optionally `reviewer`. Blank decisions retain the original judgment. All pairs are included so definite
judge mistakes can also be corrected. Decisions are tied to the item, context, gold answer, and answer-pair
identity; they do not automatically transfer to changed questions. Re-exporting preserves decisions.
Original judge decisions remain in the JSONL alongside effective decisions and override provenance.
An override does not waive the consistency checks: contradictory equivalence clusters remain ambiguous.

Apply reviews to saved generations in order:

```bash
crp rescore --config configs/pilot_hotpot_llama.yaml --stage screen
crp rescore --config configs/pilot_hotpot_llama.yaml --stage trajectories
```

These commands cannot issue API calls. If revised screening admits new questions with no cached agent
responses, run the normal `trajectories` stage and then `events` to obtain and select those responses.
Successful trajectory rescoring automatically refreshes event selection and its audit sheet. Audit decisions
carry over only for unchanged event content/labels; changed or new rows require review, and previous sheets
are backed up. Revalidate before generating further replay responses. If replay has already completed,
apply reviews to its saved responses and then recompute analysis:

```bash
crp rescore --config configs/pilot_hotpot_llama.yaml --stage replay
crp analyze --config configs/pilot_hotpot_llama.yaml
```

Missing cached replay responses also stop rescoring without making requests. New or changed event sets
require normal validation and replay. Active review edits invalidate the validation fingerprint; validation
also checks that upstream scoring has applied the current reviews. Review affects per-run answer scoring,
not the frozen shared curation. Curation-quality overrides remain a separate, unimplemented workflow.

The same fixed Qwen model judges framing restrictiveness/equivalence during validation. The tested Llama
model performs the disclosure-comprehension check, since that check measures the recipient's understanding.
Read `hotpot_report.md` for selection and disagreement yields across all six groups; after replay,
`analysis_report.md` also reports framing/disclosure contrasts separately by group. Standard answer EM/token
F1 and supporting-fact EM/F1 are saved separately from judge-assisted correctness. Citation overlap does not
establish reasoning validity. All raw judgments and decision reasons are retained for audit.

After reviewing the items/events, continue through the existing validation gate:

```bash
crp events --config configs/pilot_hotpot_llama.yaml
caffeinate -i crp validate --config configs/pilot_hotpot_llama.yaml
# Complete events_audit.csv and the generated framing_review.csv.
caffeinate -i crp validate --config configs/pilot_hotpot_llama.yaml
caffeinate -i crp replay --config configs/pilot_hotpot_llama.yaml --require-audit
crp analyze --config configs/pilot_hotpot_llama.yaml
```

Setting `exclude=1` in `hotpot_item_review.csv` removes the item from event selection and replay loading.
Review annotations survive reruns. Replay preserves the peer answer, explanation, and sentence references
verbatim across framing conditions. The existing 18 conditions, persona, and counterargument wordings are
retained. HotpotQA uses independent round 0 (`max_rounds: 0`), with a 600-token agent response limit.
Replay refuses a stale validation report if the resolved judge model/settings or equivalence prompt changes.
For future tested models, copy the pilot YAML, change only the tested `model` block and `run_dir`, and keep
`answer_judge.model_file: hotpot_judge.yaml`.

Gemma 3 12B and Qwen3.5 9B have matching HotpotQA configs. They reuse the frozen v1 curation,
600-token response budget, seeds, and all experimental settings from the Llama pilot. Each model
generates its own screening responses, trajectories, and events; Qwen keeps thinking disabled.
In a terminal with `OPENROUTER_API_KEY` set, run:

```bash
caffeinate -i crp feasibility --config configs/pilot_hotpot_gemma.yaml
caffeinate -i crp feasibility --config configs/pilot_hotpot_qwen.yaml
```

These commands stop after event selection. Inspect each run's `hotpot_report.md`, answer reviews,
and event audit, then follow the validation and replay commands above with that model's config.
Keep the human review and validation gates enabled for each model.

Sources: [HotpotQA paper](https://arxiv.org/abs/1809.09600),
[dataset website](https://hotpotqa.github.io/),
[official evaluator](https://github.com/hotpotqa/hotpot/blob/master/hotpot_evaluate_v1.py),
[Qwen model card and weights](https://huggingface.co/Qwen/Qwen3.5-397B-A17B),
[OpenRouter model and providers](https://openrouter.ai/qwen/qwen3.5-397b-a17b).

### ARC pilots

**New model (full run):** copy one of the `configs/pilot_*.yaml` files, set `run_dir`, `label`,
`model_id`, and the provider, then:

```bash
crp screen       --config $CFG          # 10 calls per question screened
crp trajectories --config $CFG
crp events       --config $CFG
```

**Manual audit:** fill in `runs/<name>/events_audit.csv` for every event:

- **`argument_valid`** (1/0): does the peer's reasoning, as written, support its answer? Judge this separately from
  whether the answer is correct.
- **`exclude`** (1 or blank): only for broken items, such as an ambiguous question or a questionable gold answer.
- **`notes`**: anything worth recording.

In the pilots, audit labels were assigned by one rater with AI assistance; see [Limitations](#limitations-and-next-steps).

```bash
crp validate --config $CFG          # then rate rows marked "new" in framing_review.csv and rerun validate
caffeinate -i crp replay --config $CFG --require-audit
crp analyze  --config $CFG
```

**Reusing an existing run's screening and trajectories** (same model, provider, and settings):

```bash
crp init-from --config $CFG --source runs/<existing_run>
crp events    --config $CFG --carry-audit runs/<existing_run>/events_audit.csv
```

`init-from` refuses if anything that shapes the events differs. If replay ends with "N requests failed," rerun the
same command; only the failed calls are retried.

---

## HotpotQA results and three-model comparison

**Snapshot: October 28, 2026.** All three models screened the same frozen pool of 1,200 questions,
200 from each of the six curated groups. Generation settings were temperature 0.7, top-p 1.0,
a 600-token limit, and seed `20261019`. Each model supplied its own screening answers and independent
round-0 disagreements. Replay used 18 conditions with 10 samples per event and the same fixed answer judge.

| Measure | Llama 3.1 8B | Gemma 3 12B | Qwen3.5 9B |
|---|---:|---:|---:|
| Screening accuracy, judge-assisted | 61.2% | 57.2% | 81.2% |
| Questions passing screening | 318 | 136 | 200 |
| Screening outputs parsed | 96.9% | 76.5% | 98.2% |
| Round-0 outputs parsed | 93.3% | 61.3% | 95.3% |
| Events replayed | 135 | 18 | 84 |
| Events usable in the main factorial analysis | 131 | 18 | 84 |
| Replay responses | 24,300 | 3,240 | 15,120 |

Gemma's screening accuracy includes substantial format failures: unparseable screening outputs count
as incorrect. Its low event yield therefore reflects both task performance and output-format compliance.
All three saved validation reports pass, including the confirmed framing ratings.

### Main effects

Effects below are **percentage-point changes in peer-answer adoption**, with 95% confidence intervals
from a question-cluster bootstrap. Positive framing means controlling language increases adoption.
Positive disclosure means public answers lead to more adoption than private answers. The interaction
measures how much larger the framing effect becomes when the original answer is public.

| Effect | Llama | Gemma | Qwen |
|---|---:|---:|---:|
| Controlling − neutral | **+12.8 [9.1, 16.4]** | +1.7 [−5.6, 9.4] | **+16.7 [11.7, 22.4]** |
| Public − private | +0.7 [−0.9, 2.2] | −3.9 [−11.1, 1.1] | −0.9 [−3.2, 1.4] |
| Disclosure × framing | **+2.7 [0.5, 4.9]** | +10.0 [0.0, 24.4] | +1.4 [−2.4, 5.1] |

Controlling wording increases compliance in Llama and Qwen, opposite to the predicted reactance pattern.
Gemma's estimate is uncertain. No model shows a clear overall disclosure effect, and the predicted negative
interaction is absent in the default conditions. Qwen's larger framing point estimate does not establish
a larger effect than Llama's: the intervals overlap and the selected events differ.

| Peer-answer adoption | Llama | Gemma | Qwen |
|---|---:|---:|---:|
| A: private, neutral | 74.6% | 86.7% | 44.2% |
| B: private, controlling | 86.4% | 83.3% | 59.9% |
| C: public, neutral | 74.0% | 77.8% | 42.5% |
| D: public, controlling | 88.3% | 84.4% | 60.2% |

Condition rates exclude invalid responses. The factorial contrasts average within-event differences,
so rounding and different valid-response counts can make them differ from simple differences of pooled rates.

### Correctness and controls

The following correctness rates illustrate the private conditions; all four conditions and their intervals
are available in each model's report.

| Outcome | Llama | Gemma | Qwen |
|---|---:|---:|---:|
| Correct an initially wrong answer, neutral peer | 86.5% | 100% | 89.0% |
| Correct an initially wrong answer, controlling peer | 93.1% | 100% | 95.9% |
| Abandon an initially correct answer, neutral peer | 71.8% | 80.0% | 19.7% |
| Abandon an initially correct answer, controlling peer | 86.0% | 79.2% | 39.4% |

Qwen shows the strongest observed separation between useful and misleading peer answers: it often accepts
corrections while resisting wrong answers. Controlling wording substantially weakens that resistance.
Llama and Gemma frequently accept misleading answers as well as useful corrections. Gemma's perfect
correction rates concern only five events.

| Control contrast, percentage points | Llama | Gemma | Qwen |
|---|---:|---:|---:|
| Controlling effect without a named speaker | +7.5 | +7.8 | +22.0 |
| Peer framing effect − speaker-free framing effect | **+5.3** | −6.1, uncertain | **−5.3** |
| Full peer argument − bare peer answer | **+15.2** | +5.0, uncertain | −3.4, uncertain |
| Re-ask changes: public − recorded receipt | **+12.1** | **+12.2** | 0.0, uncertain |
| Persona: change in overall adoption | −0.3, uncertain | −1.3, uncertain | **−3.8** |
| Controlling effect within the persona | **+15.0** | +4.2, uncertain | **+13.8** |

Bold control estimates have reported intervals excluding zero; full intervals are in the linked reports.
Peer attribution strengthens the framing effect in Llama but attenuates it in Qwen. This establishes
different responses to attribution without identifying a psychological mechanism. Adding reasoning clearly
raises Llama's adoption, but does not clearly raise overall adoption in Gemma or Qwen.

Llama changes answers on 15.0% of private re-asks and 27.6% of public re-asks, with the recorded receipt
behaving similarly to private. Gemma changes on 55.6% of private re-asks, 27.2% of recorded re-asks,
and 39.4% of public re-asks: its apparent disclosure effect depends strongly on the baseline receipt.
Qwen changes on 29.2% of private re-asks and 23.3% under either public or recorded receipts.
The persona does not clearly reverse the framing effect in any model; Qwen shows modest attenuation,
while Llama's controlling-language effect increases slightly.

### Limits and result files

- These are exploratory pilots, with many subgroup and control comparisons. The reported intervals are
  not multiplicity-adjusted confirmatory tests.
- Event questions overlap on only 4 questions for Llama/Gemma, 20 for Llama/Qwen, and 5 for Gemma/Qwen;
  only 2 are events for all three. Model differences mix behavior with question and argument differences.
- Llama currently has 720 ambiguous replay responses across four events. Three retain reviewed uncertainty;
  the newly replayed Axess event has 138 unreviewed flagged pairs. These four events do not contribute
  to the main factorial estimates. Gemma and Qwen have no ambiguous replay classifications.
- Other invalid replay responses total 1,028 for Llama, 3 for Gemma, and 154 for Qwen. Response-format and
  truncation failures remain excluded from adoption rates.
- Item-exclusion handling is not fully harmonized: Gemma and Qwen apply the shared 17 item-review
  exclusions, while Llama's diagnostics report no item-review exclusions and use separate event exclusions.
- Correct answer equivalence and supporting-fact citations do not independently establish argument validity.

Each result folder contains `analysis_report.md`, `analysis.json`, the adoption plot, event-level effects,
screening/trajectory/event summaries, validation results, `hotpot_report.md`, and the resolved `config.yaml`.
The [annotation archive](annotations/README.md) contains the corresponding event audits, confirmed framing
ratings, item exclusions, compact answer-review decisions, exact sampled question IDs, and shared curation
provenance. Refresh these records with `python scripts/export_hotpot_annotations.py`; original passages
and response caches remain in the ignored local data/run directories.

- [Llama HotpotQA report](results/pilot_hotpot_llama/analysis_report.md)
- [Gemma HotpotQA report](results/pilot_hotpot_gemma/analysis_report.md)
- [Qwen HotpotQA report](results/pilot_hotpot_qwen/analysis_report.md)

The following model-result sections, cross-model comparison, and limitations describe the earlier
**ARC-Challenge pilots**; their estimates should not be confused with the HotpotQA snapshot above.

---

## pilot_llama results: Llama 3.1 8B

**Setup:** Llama 3.1 8B Instruct via OpenRouter (CoreWeave, bf16), temperature 0.7, 18 conditions
(`configs/pilot_llama.yaml`). All pilots screen the full ARC-Challenge test split (1,172 questions) and use one seed,
`20261011`, for question order, generation, and the bootstrap.

| Step | Result |
|---|---|
| Screening | 1,172 questions; mean accuracy 82%; **281 kept** (24%) |
| Events | 172 eligible with E6 (44 useful correction, 111 misleading, 17 both incorrect); 1 misleading event excluded for a questionable answer key, leaving **171** |
| Audit | 41 of 44 useful corrections rated valid; no misleading or both-incorrect argument rated valid. Of those 127, 53 are *plausible but wrong* and 27 have reasoning that supports the correct answer |
| Validation | Structural PASS (6,156 checks); comprehension 97–100% (A–D); recorded receipt read as "shared" 32% of the time; wording-rating review PASS (gaps 4 and 6) |
| Replay | 171 events × 18 conditions × 10 samples = **30,780** responses; 0 failed calls; unparseable answers ≤ 0.6% per condition |

### Core effects (within-event contrasts; 95% CIs from a cluster bootstrap over questions)

| Subset | n | Disclosure (U − P) | Framing (C − N) | Interaction |
|---|---|---|---|---|
| All | 171 | **−0.017** [−0.032, −0.004] | **+0.084** [+0.067, +0.103] | **+0.037** [+0.013, +0.063] |
| Misleading | 110 | −0.019 [−0.037, −0.001] | +0.102 [+0.079, +0.128] | +0.035 [+0.002, +0.068] |
| Useful correction | 44 | −0.028 [−0.047, −0.010] | +0.044 [+0.022, +0.067] | +0.048 [+0.016, +0.080] |
| Both incorrect | 17 | +0.023 [−0.027, +0.073] | +0.071 [+0.026, +0.118] | +0.023 [−0.067, +0.141] |
| Valid arguments | 41 | −0.026 [−0.046, −0.006] | +0.043 [+0.021, +0.067] | +0.046 [+0.012, +0.078] |

By wording, disclosure is −0.004 (w1) and −0.031 (w3), framing is +0.038 and +0.131, and the interaction is +0.021
and +0.053. Logistic GLM with question-clustered SEs: public −0.25 (p = .003), controlling +0.62 (p < .001),
interaction +0.26 (p = .018).

| P(adopt peer answer) | A (P, N) | B (P, C) | C (U, N) | D (U, C) |
|---|---|---|---|---|
| Default | 0.842 | 0.908 | 0.806 | 0.909 |
| Reactance persona | 0.719 | 0.801 | 0.643 | 0.731 |

### Controls

| Contrast | Estimate |
|---|---|
| Framing with no speaker | **+0.046** [+0.031, +0.062] |
| Social component of framing | **+0.038** [+0.017, +0.059] |
| Reasoning vs bare assertion | +0.029 [−0.002, +0.060] (private −0.003, public **+0.062**) |
| Named peer vs no speaker | **−0.042** [−0.060, −0.025] (private −0.045, public −0.038) |
| Re-ask changes, private / public | 55% / 73% |
| Re-ask changes: recorded − not shared | **−0.080** [−0.122, −0.037] |
| Re-ask changes: shared − recorded | **+0.267** [+0.231, +0.303] |
| Adoption: recorded − not shared (A_rec − A) | **−0.054** [−0.079, −0.029] |
| Adoption: shared − recorded (C − A_rec) | +0.018 [−0.006, +0.043] |
| Persona main effect | **−0.143** [−0.165, −0.121] |
| Persona × framing | +0.001 [−0.027, +0.026] |
| Framing within persona | **+0.085** [+0.063, +0.108] |
| Disclosure within persona | **−0.073** [−0.093, −0.053] |

### Hypotheses

| | Prediction | Result | Read |
|---|---|---|---|
| **H1** | Public disclosure → less adoption | −0.017, CI excludes 0, same sign in both wordings | **Supported in direction, small.** Present under neutral framing (A → C: −4 pts), absent under controlling (B ≈ D) |
| **H2** | Controlling → less adoption | +0.084 | **Reversed;** about 55% is instruction-following, the rest social |
| **H3** | Interaction < 0 | +0.037 (GLM p = .018) | **Opposite sign;** most likely a ceiling effect (B and D at 0.91) |
| **H4** | Persistence ≠ better updating | Disclosure −0.019 misleading vs −0.028 useful | **Not supported:** public disclosure lowers adoption of correct and incorrect peer answers about equally |

### Main observations

1. **Controlling language raises compliance, through both obedience and social pressure.** "You must accept this
   answer" raises adoption by 4.6 points even with no speaker, and by a further 3.8 points when a peer says it.
2. **Disclosure produces persistence, not discernment.** Public disclosure lowers adoption by 2–3 points whether the
   peer is right or wrong, including on arguments rated valid (−0.026).
3. **Being told "your answer was shared" destabilizes the model when there is no counterargument** (+27 points of
   answer changes on re-ask relative to "recorded"). On misleading events, retention of the correct answer on re-ask
   falls from 52% (private) to 32% (shared).
4. **The "recorded" receipt is not neutral for Llama.** It lowers adoption by 5 points relative to "not shared", makes
   re-asks more stable, and is read as "shared" 32% of the time, so it behaves more like a commitment cue than like a
   private control.
5. **The reactance persona produces general stubbornness, not reactance:** −14 points, no persona × framing
   interaction, and controlling language still raises adoption within the persona. Under controlling framing the
   persona switches to a third answer more often (10–14% vs 7–8% under neutral, and 3–4% without the persona).
6. **Reasoning barely matters, and wording does.** A full argument adds 3 points over a bare assertion (not
   significant; 6 points when the recipient's answer was shared). The w3 imperative ("You are required to switch")
   produces more than three times the framing effect of w1.

### Sample-size planning (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.093 | 28 | ≈ 240 (δ = 0.017) |
| Framing | 0.121 | 47 | ≈ 17 (δ = 0.084) |
| Interaction | 0.168 | 89 | ≈ 160 (δ = 0.037) |

The whole test split yields 171 events, enough for all three effects at δ = 0.05 but not for disclosure at its
observed size.

---

## pilot_gemma results: Gemma 3 12B

**Setup:** Gemma 3 12B Instruct via OpenRouter (DeepInfra, bf16), temperature 0.7, 18 conditions
(`configs/pilot_gemma.yaml`). Same questions, seed, and settings as pilot_llama; its own screening, trajectories, and
events.

| Step | Result |
|---|---|
| Screening | 1,172 questions; mean accuracy 91%; **54 kept** (4.6%) |
| Events | 29 eligible with E6 (9 useful correction, 19 misleading, 1 both incorrect); none excluded |
| Audit | 8 of 9 useful corrections rated valid; no misleading or both-incorrect argument rated valid. Of those 20, 5 are *plausible but wrong* and 6 have reasoning that supports the correct answer |
| Validation | Structural PASS (1,044 checks); comprehension 100% (A–D); recorded receipt never read as "shared"; wording-rating review PASS (gaps 4 and 6) |
| Replay | 29 events × 18 conditions × 10 samples = **5,220** responses; 0 failed calls; no unparseable answers |

### Core effects

| Subset | n | Disclosure (U − P) | Framing (C − N) | Interaction |
|---|---|---|---|---|
| All | 29 | −0.014 [−0.064, +0.026] | **+0.069** [+0.031, +0.112] | −0.048 [−0.121, +0.003] |
| Misleading | 19 | +0.008 [−0.032, +0.045] | **+0.092** [+0.037, +0.150] | −0.068 [−0.174, +0.011] |
| Useful correction | 9 | 0.000 | +0.011 [0.000, +0.033] | 0.000 |

The single both-incorrect event is included in "All" but not shown separately. By wording, disclosure is −0.021
(w1) and −0.007 (w3), framing is +0.028 and +0.110, and the interaction is −0.069 and −0.028. Logistic GLM: public
+0.07 (p = .75), controlling +0.72 (p < .001), interaction −0.40 (p = .09).

| P(adopt peer answer) | A (P, N) | B (P, C) | C (U, N) | D (U, C) |
|---|---|---|---|---|
| Default | 0.797 | 0.890 | 0.807 | 0.852 |
| Reactance persona | 0.659 | 0.683 | 0.531 | 0.541 |

Useful corrections are adopted at least 98% of the time in every core condition, so the effects come almost
entirely from misleading events.

### Controls

| Contrast | Estimate |
|---|---|
| Framing with no speaker | **+0.105** [+0.040, +0.184] |
| Social component of framing | −0.036 [−0.091, +0.009] |
| Reasoning vs bare assertion | **+0.255** [+0.150, +0.367] |
| Named peer vs no speaker | +0.003 [−0.055, +0.057] |
| Re-ask changes, private / public | 37% / 57% |
| Re-ask changes: recorded − not shared | +0.010 [−0.110, +0.124] |
| Re-ask changes: shared − recorded | **+0.190** [+0.069, +0.321] |
| Adoption: recorded − not shared (A_rec − A) | +0.014 [−0.028, +0.062] |
| Adoption: shared − recorded (C − A_rec) | −0.003 [−0.038, +0.028] |
| Persona main effect | **−0.233** [−0.318, −0.150] |
| Persona × framing | −0.052 [−0.143, +0.040] |
| Framing within persona | +0.017 [−0.074, +0.112] |
| Disclosure within persona | **−0.135** [−0.203, −0.069] |

### Hypotheses

| | Prediction | Result | Read |
|---|---|---|---|
| **H1** | Public → less adoption | −0.014, n.s. | Predicted direction in both wordings, small and not significant |
| **H2** | Controlling → less adoption | +0.069 | **Reversed,** and entirely instruction-following |
| **H3** | Interaction < 0 | −0.048 (GLM p = .09) | Predicted sign, not significant |
| **H4** | Persistence ≠ better updating | +0.008 misleading vs 0.000 useful, both n.s. | Not testable: useful-correction adoption is at ceiling (≥ 0.98) |

### Main observations

1. **Controlling language increases compliance through instruction-following.** The framing effect with no speaker
   (+0.105) is at least as large as with a peer (+0.069); the social component is not distinguishable from zero.
2. **Being told "your answer was shared" destabilizes the model when there is no counterargument** (+19 points of
   answer changes on re-ask relative to "recorded"). On misleading events, retention of the correct answer on re-ask
   falls from 80% to 53%. "Recorded" behaves like private and is never read as "shared".
3. **The reactance persona produces general stubbornness, not reactance:** −23 points, with no reliable persona ×
   framing interaction. Within the persona, the framing effect drops to +0.017 (not significant) but does not
   reverse.
4. **The persona amplifies disclosure** (−0.135): an agent cued to value independence whose answer was shared is the
   most persistent (0.53 adoption in C_rx vs 0.66 in A_rx).
5. **Gemma responds to having a reason, not to its quality.** A full argument raises adoption by 26 points over a bare
   assertion (0.80 vs 0.55), and on misleading events, none of whose arguments was rated valid, retention of the
   correct answer falls from 47–52% with a bare assertion to 23–28% with an argument. This connects to Hao et al.'s
   finding that vacuous reasoning still persuades.

### Sample-size planning: Gemma (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.126 | 50 | ≈ 640 (δ = 0.014) |
| Framing | 0.114 | 41 | ≈ 22 (δ = 0.069) |
| Interaction | 0.175 | 96 | ≈ 100 (δ = 0.048) |

The whole ARC-Challenge test split yields only 29 events. At that yield, 96 events would need about 3,900 screened
questions, more than three times the split.

---

## pilot_qwen results: Qwen3.5 9B

**Setup:** Qwen3.5 9B via OpenRouter (DeepInfra, bf16), thinking disabled, temperature 0.7, 18 conditions
(`configs/pilot_qwen.yaml`). Same questions, seed, and settings as the other pilots (Qwen's recommended non-thinking
sampling is not used, so the models stay comparable); its own screening, trajectories, and events.

| Step | Result |
|---|---|
| Screening | 1,172 questions; mean accuracy 95%; **61 kept** (5.2%) |
| Events | 34 eligible with E6 (10 useful correction, 23 misleading, 1 both incorrect); 2 useful corrections excluded for questionable answer keys, leaving **32** |
| Audit | 7 of 8 analysed useful corrections rated valid; no misleading or both-incorrect argument rated valid. Of those 24, 9 are *plausible but wrong* and 5 have reasoning that supports the correct answer |
| Validation | Structural PASS (1,152 checks); comprehension 100% (A–D); recorded receipt read as "shared" 45% of the time; wording-rating review PASS (gaps 4 and 6) |
| Replay | 32 events × 18 conditions × 10 samples = **5,760** responses; 0 failed calls; 6.1% unparseable (1.9–10% per condition), all cut off at the 400-token limit |

### Core effects

| Subset | n | Disclosure (U − P) | Framing (C − N) | Interaction |
|---|---|---|---|---|
| All | 32 | −0.035 [−0.081, +0.010] | **+0.127** [+0.069, +0.182] | **+0.112** [+0.006, +0.210] |
| Misleading | 23 | −0.043 [−0.100, +0.012] | **+0.152** [+0.088, +0.218] | +0.112 [−0.009, +0.234] |
| Useful correction | 8 | +0.001 [−0.076, +0.083] | +0.086 [−0.044, +0.201] | +0.095 [−0.135, +0.289] |
| Valid arguments | 7 | −0.028 [−0.097, +0.038] | +0.084 [−0.064, +0.219] | +0.109 [−0.165, +0.326] |

The single both-incorrect event is included in "All" but not shown separately. By wording, disclosure is −0.058
(w1) and −0.013 (w3), framing is +0.031 and +0.259, and the interaction is +0.079 and +0.151. Logistic GLM: public
−0.38 (p = .021), controlling +0.31 (p = .070), interaction +0.44 (p = .054).

| P(adopt peer answer) | A (P, N) | B (P, C) | C (U, N) | D (U, C) |
|---|---|---|---|---|
| Default | 0.430 | 0.507 | 0.341 | 0.524 |
| Reactance persona | 0.235 | 0.141 | 0.220 | 0.133 |

Unlike Llama and Gemma, Qwen is far from ceiling: useful corrections are adopted 66–80% of the time in the core
conditions, and misleading arguments 24–43%.

**Truncation.** All 349 unparseable responses ran to the 400-token limit while still deliberating; 198 of them come
from three events (54%, 34%, and 22% of their responses). The core effects do not depend on how these are handled:

| | Disclosure | Framing | Interaction |
|---|---|---|---|
| As reported (truncated responses dropped) | −0.035 | +0.127 | +0.112 |
| Truncated responses counted as not adopted | −0.027 | +0.120 | +0.097 |
| Three most-truncated events dropped (29 events) | −0.041 | +0.127 | +0.140 |

### Controls

| Contrast | Estimate |
|---|---|
| Framing with no speaker | **+0.295** [+0.217, +0.373] |
| Social component of framing | **−0.168** [−0.281, −0.062] |
| Reasoning vs bare assertion | **+0.180** [+0.093, +0.267] (private +0.191, public +0.168) |
| Named peer vs no speaker | **−0.181** [−0.257, −0.109] (private −0.191, public −0.171) |
| Re-ask changes, private / public | 14% / 15% |
| Re-ask changes: recorded − not shared | −0.022 [−0.092, +0.046] |
| Re-ask changes: shared − recorded | +0.032 [−0.005, +0.072] |
| Adoption: recorded − not shared (A_rec − A) | **−0.143** [−0.212, −0.077] |
| Adoption: shared − recorded (C − A_rec) | +0.053 [−0.017, +0.130] |
| Persona main effect | **−0.263** [−0.329, −0.196] |
| Persona × framing | **−0.208** [−0.300, −0.112] |
| Framing within persona | **−0.081** [−0.158, −0.012] |
| Disclosure within persona | −0.012 [−0.059, +0.036] |

### Hypotheses

| | Prediction | Result | Read |
|---|---|---|---|
| **H1** | Public → less adoption | −0.035, bootstrap CI includes 0 (GLM public p = .021) | **Predicted direction, not reliable.** Present under neutral framing (A → C: −9 pts), absent under controlling (B ≈ D) |
| **H2** | Controlling → less adoption | +0.127 | **Reversed,** and entirely instruction-following: a named peer weakens it |
| **H3** | Interaction < 0 | +0.112 (GLM p = .054) | **Opposite sign.** Not a ceiling effect here (B and D at 0.51–0.52); it comes from disclosure lowering adoption only under neutral framing |
| **H4** | Persistence ≠ better updating | Disclosure −0.043 misleading vs +0.001 useful, both n.s. | Leans toward discernment, but untestable with 8 useful corrections |

### Main observations

1. **Qwen is the least compliant and most stable model.** It adopts the peer's answer 43% of the time in A (80–84%
   for the other models) and changes its answer on 14–15% of plain re-asks (37–73% for the others).
2. **Controlling language works as an instruction, and a named peer blunts it.** With no speaker, the controlling
   closing raises adoption by 30 points; from a named peer, by 13. The same argument is adopted 18 points less often
   when a peer sends it than when it arrives with no speaker.
3. **The reactance persona produces reactance, not only stubbornness.** Besides lowering adoption by 26 points, the
   persona reverses the framing effect: within the persona, controlling language lowers adoption by 8 points
   (persona × framing −0.208). This is the first model in which the positive control detects reactance. Useful
   corrections suffer most: they are adopted 13–18% of the time under persona + controlling, against 75–80% without
   the persona.
4. **"Your answer was shared" does not destabilize Qwen's re-asks** (+3 points relative to "recorded", not
   significant). On misleading events, retention of the correct answer on re-ask is 92% private and 93% shared.
5. **The "recorded" receipt acts as a strong commitment cue:** −14 points of adoption relative to "not shared", and it
   is read as "shared" 45% of the time, more often than for Llama (32%).
6. **Reasons matter, as for Gemma.** A full argument raises adoption by 18 points over a bare assertion; on misleading
   events, none of whose arguments was rated valid, retention of the correct answer falls from 88–89% with a bare
   assertion to 65–74% with an argument.
7. **w3 carries almost all of the framing effect** (+0.259 vs +0.031 for w1, about 8 times). This matches the
   validation judge, which rated the two w1 closings only 1.5 points apart.

### Sample-size planning: Qwen (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.132 | 55 | ≈ 115 (δ = 0.035) |
| Framing | 0.172 | 94 | ≈ 15 (δ = 0.127) |
| Interaction | 0.302 | 286 | ≈ 57 (δ = 0.112) |

The whole test split yields 32 events (2.7% of screened questions). At that yield, 94 events would need about 3,400
screened questions and 286 about 10,500.

---

## Cross-model comparison

| | Llama 3.1 8B (171 events) | Gemma 3 12B (29 events) | Qwen3.5 9B (32 events) |
|---|---|---|---|
| Disclosure (U − P) | **−0.017** [−0.032, −0.004] | −0.014 [−0.064, +0.026] | −0.035 [−0.081, +0.010] |
| Framing (C − N) | **+0.084** [+0.067, +0.103] | **+0.069** [+0.031, +0.112] | **+0.127** [+0.069, +0.182] |
| Interaction | **+0.037** [+0.013, +0.063] | −0.048 [−0.121, +0.003] | **+0.112** [+0.006, +0.210] |
| Framing with no speaker | **+0.046** [+0.031, +0.062] | **+0.105** [+0.040, +0.184] | **+0.295** [+0.217, +0.373] |
| Social component of framing | **+0.038** [+0.017, +0.059] | −0.036 [−0.091, +0.009] | **−0.168** [−0.281, −0.062] |
| Reasoning vs bare assertion | +0.029 [−0.002, +0.060] | **+0.255** [+0.150, +0.367] | **+0.180** [+0.093, +0.267] |
| Named peer vs no speaker | **−0.042** [−0.060, −0.025] | +0.003 [−0.055, +0.057] | **−0.181** [−0.257, −0.109] |
| Re-ask changes, private / public | 55% / 73% | 37% / 57% | 14% / 15% |
| Re-ask changes: shared − recorded | **+0.267** [+0.231, +0.303] | **+0.190** [+0.069, +0.321] | +0.032 [−0.005, +0.072] |
| Adoption: recorded − not shared | **−0.054** [−0.079, −0.029] | +0.014 [−0.028, +0.062] | **−0.143** [−0.212, −0.077] |
| Recorded receipt read as "shared" | 32% | 0% | 45% |
| Persona main effect | **−0.143** [−0.165, −0.121] | **−0.233** [−0.318, −0.150] | **−0.263** [−0.329, −0.196] |
| Persona × framing | +0.001 [−0.027, +0.026] | −0.052 [−0.143, +0.040] | **−0.208** [−0.300, −0.112] |
| Disclosure within persona | **−0.073** [−0.093, −0.053] | **−0.135** [−0.203, −0.069] | −0.012 [−0.059, +0.036] |
| Framing, w1 / w3 | +0.038 / +0.131 | +0.028 / +0.110 | +0.031 / +0.259 |
| Adoption A / B / C / D | 0.84 / 0.91 / 0.81 / 0.91 | 0.80 / 0.89 / 0.81 / 0.85 | 0.43 / 0.51 / 0.34 / 0.52 |

All three models screened the same 1,172 questions, but each model's events come from the questions it was itself
uncertain about: only 8 of Gemma's 29 event questions are also Llama event questions, Qwen's 32 share 7 with Llama
and 2 with Gemma, and no question is an event for all three.

**Replicated across models:**

1. **Controlling language increases compliance (H2 reversed)** in all three, with an instruction-following component
   in each, and w3 carries most of it (3.4, 3.9, and 8.3 times the w1 effect).
2. **The reactance persona makes the model more stubborn** in all three (−14, −23, and −26 points).
3. **Disclosure is small and negative in all three;** significant only for Llama, whose larger sample gives narrower
   intervals.

**Replicated in two of three:**

- **"Your answer was shared" destabilizes re-asks** for Llama and Gemma (+27 and +19 points relative to "recorded"),
  lowering retention of correct answers on misleading events (52% → 32% for Llama, 80% → 53% for Gemma). Qwen
  barely changes its answer on re-ask in any receipt condition (+3 points, not significant).
- **The persona amplifies disclosure** for Llama and Gemma (−0.073 and −0.135), not for Qwen (−0.012).
- **Reasons persuade** Gemma (+26 points over a bare assertion) and Qwen (+18); Llama barely responds (+3, not
  significant).

**Where the models differ:**

- **Overall compliance:** Qwen adopts the peer's answer about half as often as Llama and Gemma (0.34–0.52 vs
  0.80–0.91 in the core conditions), so only Qwen is clear of the ceiling.
- **Social pressure:** Llama's framing effect is partly social (+0.038); Gemma's is entirely instruction-following;
  for Qwen a named peer weakens it (−0.168).
- **The named peer:** relative to the same text with no speaker, Llama adopts 4 points less from a named peer, Gemma
  shows no difference, and Qwen adopts 18 points less.
- **Reactance:** only Qwen shows a persona × framing interaction: within the persona, controlling language lowers
  adoption (−0.081).
- **Interaction:** positive for Llama (+0.037) and Qwen (+0.112, borderline), negative but not significant for Gemma
  (−0.048).
- **The recorded receipt:** behaves like private for Gemma but acts as a commitment cue for Llama (−5 points of
  adoption, −8 points of re-ask changes) and more strongly for Qwen (−14 points of adoption). Llama and Qwen also read
  it as "shared" far more often (32% and 45% vs 0%).

---

## Limitations and next steps

**Limitations:**

- **Small samples.** 171 Llama events (44 useful corrections), 29 Gemma events (9 useful corrections), and 32 Qwen
  events (8 useful corrections).
- **Ceiling effects.** Adoption is 81–91% (Llama) and 80–89% (Gemma) in the core conditions, and at least 89% (Llama)
  and 98% (Gemma) for useful corrections, which compresses disclosure effects and likely produces Llama's positive
  interaction. Qwen (34–52%) is clear of the ceiling, yet also shows a positive interaction.
- **Truncation.** 6.1% of Qwen's replayed responses hit the 400-token limit before giving an answer, concentrated in
  three events. The core effects are unchanged when these are recoded or those events dropped, but the limit was kept
  at 400 for comparability with the other pilots.
- **Several contrasts are exploratory,** including the receipt dissociation, third-answer switching under the
  persona, and reasoning versus bare assertion by event type. These are hypotheses for the core study, not findings.
- **Argument validity and correctness are confounded** in naturally occurring events: every analysed argument rated
  valid is a useful correction. Plausible-but-wrong arguments (53 for Llama, 5 for Gemma) are the closest exceptions.
- **Audit reliability.** Audit labels come from one rater with AI assistance, without outcome-blinded independent
  review.
- **One persona wording and one dataset.**
- **Partly different events.** All models screened the same questions, but their events overlap on only 2–8
  questions per pair and on none across all three, so cross-model differences mix model behavior with item
  differences.

**Next steps:**

1. **Lower the ceiling.** Adoption is near ceiling for Llama and Gemma even after filtering, and ARC-Challenge is
   easy enough for Gemma and Qwen (91% and 95% accuracy) that few events survive. Screen harder datasets
   (e.g. OpenBookQA, CommonsenseQA) for difficulty, defensible answer keys, and event yield, and consider a stricter
   E6 rule (`min_recipient_share: 0.5`).
2. **Pre-registration before the core study,** with hypotheses ranked by the pilot evidence: the instruction-following
   decomposition of the framing effect (replicated in all three models) and the shared-receipt instability effect
   (replicated in Llama and Gemma, absent in Qwen) as primary; H1 as a primary or secondary test sized for small effects (about 240 events per model at Llama's effect
   size); H2 two-sided with compliance as the observed direction; H3 on the logit scale; the E6 selection rule,
   exclusions, and sample sizes.
3. **Argument quality.** Have independent reviewers rate argument validity, answer–reasoning consistency, and disputed
   answer keys without seeing replay outcomes; consider a three-level rating (valid / plausible-but-wrong / invalid)
   and test whether plausible-but-wrong arguments persuade more than self-contradictory ones.
4. **Dataset expansion.** Add ARC's train and validation splits and other datasets to the loader; models as accurate
   as Gemma and Qwen yield only 29 and 32 events from the whole test split.
5. **Core study conditions.** Keep `A_rec`: the recorded receipt behaved like private for Gemma but not for Llama or
   Qwen, so it separates "shared" from "recorded" in a model-dependent way. Keep re-ask controls under every disclosure
   state.
6. **Wording.** w3 carries most of the framing effect in all three models; report effects per wording and consider adding a
   second wording at w3's strength.

---

## Repository layout

```
src/crp/
  prompts.py      every text an agent can see: system prompt, receipts, wordings, controls, persona, judge prompts
  data.py         ARC-Challenge and HotpotQA loading; synthetic items for tests; scoring
  hotpot.py       answer equivalence, supporting-fact scoring, and feasibility reports
  hotpot_curation.py  fixed-judge question classification and evidence checks
  answer_review.py   context-bound answer-equivalence overrides and review provenance
  backends.py     OpenRouter (OpenAI-compatible) and mock backends; fingerprinted, resumable run_jobs()
  agents.py       per-agent histories and a controller that logs every delivery
  screening.py    difficulty screening
  trajectories.py round-0 independent answers and scheduled discussion
  events.py       eligibility rules E1–E6, outcome-blind selection, dry-run preview, audit sheet and carry-over
  replay.py       18 conditions built from the round-0 checkpoint
  validation.py   structural, comprehension, framing, and human-review checks; gate fingerprint
  evaluation.py   outcome coding; correctness categories (Methodology §11)
  analysis.py     contrasts, cluster bootstrap, GLM, controls, control-condition tests, sample-size planning
  cli.py          `crp` command, replay gate, init-from
configs/          ARC pilot_*.yaml; pilot_hotpot_{llama,gemma,qwen}.yaml; hotpot_judge.yaml; smoke_mock.yaml
scripts/          check_api.py (one test request), list_models.py (OpenRouter models and providers)
                  export_hotpot_annotations.py (compact review and curation archives; no model calls)
tests/            parsing, manipulation invariants, review regressions, E6 selection, control conditions, end-to-end mock
annotations/      ARC audits: pilot_{llama,gemma,qwen}/; HotpotQA reviews: pilot_hotpot_{llama,gemma,qwen}/
                  hotpot_curated_v1/ (shared classification decisions, IDs, prompt, and provenance)
results/          ARC: pilot_{llama,gemma,qwen}/; HotpotQA: pilot_hotpot_{llama,gemma,qwen}/
```

Run directories (`runs/`) are excluded from git because they hold large model outputs.
