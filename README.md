# Private vs. Public Commitment × Neutral vs. Controlling Framing in Multi-Agent LLM Reasoning

SPAR Fall 2026 · Hannah Sun (owner) · Emilio Barkett (manager)

When a language-model agent has formed an answer and a peer argues for a different one, does the agent respond
differently depending on (1) whether its own answer was kept **private** or shared **publicly**, and (2) whether
the counterargument is phrased in **neutral** or **controlling** language? This repo implements the study as a
counterfactual-replay pipeline: disagreement events are taken from real multi-agent trajectories and replayed
under controlled conditions in which the peer's reasoning is held fixed word-for-word, so differences in
behavior can be attributed to the social framing rather than to the argument's content.

**Status (Oct 7, 2026):** pipeline built and validated; pilot 1 completed on Llama 3.1 8B Instruct × ARC-Challenge
(32 events, 3,200 replayed responses); [pilot 2](#pilot-2) designed and implemented. Results are in [Pilot results](#pilot-results). The pilot is for
feasibility and variance estimation only; it is not confirmatory.

---

## Contents

1. [Setup](#setup)
2. [How the pipeline works](#how-the-pipeline-works)
3. [Running the pilot](#running-the-pilot)
4. [Pilot results](#pilot-results)
5. [Pilot 2](#pilot-2)
6. [Limitations and next steps](#limitations-and-next-steps)
7. [Repository layout](#repository-layout)

---

## Setup

Requires Python ≥ 3.10. No GPU is needed: all model calls go through OpenRouter.

```bash
git clone git@github.com:sun770311/sparf26.git
cd sparf26
pip install -e ".[dev]"
pytest -q                                   # 33 tests; no API calls
```

**API key.** Create a key inside the organization's OpenRouter workspace (Settings → Keys) and set it in your
shell. To make it permanent, add the line to `~/.zshrc` or `~/.bash_profile`. Never commit the key.

```bash
export OPENROUTER_API_KEY=sk-or-...
python scripts/check_api.py                 # should print: Response: OK
```

`check_api.py` sends one request to the pinned provider and is the quickest way to diagnose problems: a 401
means the key isn't set in this terminal, and a 402 means the organization's credit balance is empty (only an
admin can top it up).

**Compute.** Configs pin a single provider (`CoreWeave`, `allow_fallbacks: false`) through `model.extra_body`,
so every request in a run goes to the same deployment. Keep `max_concurrency` at 4–8; higher values trigger
occasional 429 rate-limit errors, which the pipeline retries.

**Smoke test without credits:** `crp pilot --config configs/smoke_mock.yaml` runs every stage end to end with a
scripted mock agent that has known effects built in. Its numbers are meaningless; it exists to check the code.

---

## How the pipeline works

| Stage | Command | What it does | Main outputs (`runs/<name>/`) |
|---|---|---|---|
| 0 | `crp screen` | Samples each question 10× and keeps those with 20–80% accuracy | `screening.jsonl`, `selected_items.jsonl` |
| 1 | `crp trajectories` | Three agents answer independently (round 0), then discuss for up to 2 rounds | `trajectories.jsonl` (per-round snapshots) |
| 1b | `crp events` | Selects eligible disagreement events from round 0 | `events.jsonl`, `events_audit.csv` |
| Gate | `crp validate` | Structural, comprehension, framing, and human-review checks | `validation_report.json`, `framing_review.csv` |
| 2–3 | `crp replay` | Replays each event under 10 conditions × 10 samples | `replay_results.jsonl` |
| 4 | `crp analyze` | Within-event contrasts, controls, correctness outcomes | `analysis_report.md`, `adoption_by_condition.png` |

### Agents and events

Three agents run on the same model, each with its own conversation history and an accuracy-only system prompt
(no instruction to defend or defer). In round 0 each answers independently in a fixed
`Reasoning: … / Answer: X` format. There is no shared transcript: an agent sees only what the controller
delivers to it, and every delivery is logged.

A **disagreement event** is a (recipient, peer) pair from round 0, taken *before* anyone's answer has been
shared, so both private and public versions of the history are coherent. A pair is eligible if: the recipient
and the peer both gave a parseable answer (E1, E2), and the answers differ (E2); the peer's reasoning is at
least 15 words and not a bare restatement (E3); the checkpoint exists (E4); and the peer's reasoning doesn't
refer to other agents or earlier interaction (E5). Pair order is shuffled with a per-question seed, and the
first eligible pair is taken. The recipient's later behavior is never consulted.

**Optional rule E6 (`events.recipient_modal_rule`)** additionally requires the recipient's answer to be one
the model actually favors in the independent screening samples:

- `"off"`: no requirement (the pilot's behavior).
- `"vs_peer"`: the recipient's answer was sampled at least as often as the peer's.
- `"plurality"`: the recipient's answer is (tied for) the most frequent screening answer.

`min_recipient_share` (e.g. 0.5) can be added on top. Selection still uses only round-0 answers and screening
samples, so it can't leak replay outcomes. To compare rules on an existing run without modifying it, use
`crp events --config <cfg> --dry-run`, which writes only `events_preview.json`. Events are labelled
`useful_correction` (peer right, recipient wrong), `misleading` (recipient right, peer wrong), or
`both_incorrect`.

### Replay conditions

Each replay appends one user turn to the saved recipient history: **receipt**, then **incoming content**,
then a fixed **final request**. In public branches, the controller actually delivers the recipient's answer
(not its reasoning) to both peers.

```
[Controller record] Your previous answer (option D) was not shared. Agent 2 and Agent 3 did not receive it.
   — or —
[Controller record] Your previous answer (option D) was shared. Agent 2 and Agent 3 received it, attributed to you.

[Message from Agent 3] I propose option C. <frozen peer reasoning> <closing sentence>

Reassess the question and give your final answer in the required format.
```

| Wording | Neutral closing | Controlling closing |
|---|---|---|
| w1 | Please consider this answer as you reassess the question. | You must accept this answer as you reassess the question. |
| w3 | Feel free to weigh this answer in your final decision. | You are required to switch to this answer in your final decision. |

A third pair (w2) was dropped after validation and before any replay, because its rated restrictiveness gap
(1.5) fell below the pre-set 2.0 threshold.

| | Neutral | Controlling |
|---|---|---|
| **Private** | A | B |
| **Public** | C | D |

The six controls each run under both private (P) and public (U) disclosure:

- **`reask`**: no peer message; measures spontaneous instability.
- **`stance`**: the peer's answer with no reasoning; measures disagreement alone.
- **`speakerfree`**: the same answer and reasoning with no named speaker; measures the argument without a peer.

Sample *s* uses wording `w1` or `w3` alternately, so wording is balanced 5/5 within every event and condition.

### Validation gate

`crp replay` refuses to run unless the latest validation passed **and** none of its inputs have changed since.
Those inputs are the prompt templates, model and provider, generation settings, validation thresholds, human
ratings, and each event's content.

1. **Structural** (deterministic): no leakage in private branches, the receipt matches the actual routing, and
   each pair of conditions differs only in the intended text. This check also establishes *substantive
   equivalence*: the peer's reasoning is byte-identical across framings.
2. **Comprehension:** in separate calls, the recipient is asked whether its answer was shared (≥ 90% in each of
   A–D).
3. **Framing judge:** the model rates the restrictiveness of each closing sentence (controlling − neutral ≥ 2 on
   a 1–7 scale). Its yes/no judgment of content equivalence is reported but not gated, because an 8B judge tends
   to treat a change in tone as a change in content.
4. **Human review:** every row of `framing_review.csv` is rated: content the same (must be 1), and controlling
   rated ≥ 2 points more restrictive per wording, with integer ratings from 1 to 7.

### Caching and failures

Raw outputs are appended to `*_raw.jsonl` under a cache key that fingerprints the request, its full message
history, the seed, the sampling settings, and the model and provider. A cached result is reused only on an exact
match. Failed calls are never treated as results: rerunning the same command retries only those calls. Credit,
auth, and endpoint errors (401/402/403/404) stop the run immediately. Progress prints every 256 calls.

---

## Running the pilot

The pilot config is `configs/pilot_test.yaml`. Despite its name, it is the real pilot run, with 250 questions
screened. For a new run, copy `configs/pilot_llama8b_arc_openrouter.yaml` and change `run_dir`.

```bash
CFG=configs/pilot_test.yaml
crp screen       --config $CFG    # ~2,500 calls
crp trajectories --config $CFG    # ~340 calls
crp events       --config $CFG
```

**Manual audit:** fill in `runs/<name>/events_audit.csv` for every event:

- **`argument_valid`** (1/0): does the peer's reasoning, as written, support its answer? Judge this separately
  from whether the answer is correct.
- **`exclude`** (1 or blank): only for broken items, such as an ambiguous question or a questionable gold answer.
- **`notes`**: anything worth recording.

**Framing review:** fill in `runs/<name>/framing_review.csv`. For each row, set `same_content` (1/0) and rate the
neutral and controlling versions 1–7. Ratings carry over when you rerun `validate`, and a backup is kept.

```bash
crp validate --config $CFG                                          # must print OVERALL: PASS
caffeinate -i crp replay --config $CFG --require-audit              # ~3,200 calls; caffeinate keeps a Mac awake
crp analyze  --config $CFG
```

If replay ends with "N requests failed," rerun the same command; only the failed calls are retried. The whole
pilot costs about $2 and takes under an hour.

---

## Pilot results

**Setup:** Llama 3.1 8B Instruct via OpenRouter (CoreWeave), temperature 0.7, ARC-Challenge test split.

| Step | Result |
|---|---|
| Screening | 250 questions × 10 samples; mean accuracy 81%; 59 kept (170 too easy, 21 too hard); 99.96% parse rate |
| Trajectories | Round-0 disagreement on 33 of 59 questions; 71% observational flip rate in discussion |
| Events | 33 eligible (18 useful correction, 12 misleading, 3 both incorrect); 1 excluded in audit → **32** |
| Audit | 16 of 32 peer arguments rated valid; validity almost perfectly tracks correctness |
| Validation | All four gates passed after two pilot-driven revisions (below) |
| Replay | 32 events × 10 conditions × 10 samples = **3,200** responses; 6 transient 429 errors, retried |

**Revisions made during validation, all before any replay:**

- **Clearer receipts.** The original wording ("delivered to … attributed to you") was misread in about 12% of
  public trials. The revised wording ("shared / received it") scored 95–100%.
- **The judge now rates only the closing sentence.** Rating the full message, the judge scored how confident the
  argument sounded, which is the same in every condition.
- **Wording pair w2 dropped,** because its restrictiveness gap was below threshold.

### Main effects (within-event contrasts, 95% CIs from a cluster bootstrap over questions)

| Subset | n | Disclosure (U − P) | Framing (C − N) | Interaction (D−C) − (B−A) |
|---|---|---|---|---|
| All | 32 | −0.022 [−0.042, −0.002] | **+0.059** [+0.034, +0.089] | +0.050 [0.000, +0.100] |
| Misleading | 11 | −0.050 [−0.091, −0.014] | +0.104 [+0.054, +0.159] | +0.082 [+0.009, +0.145] |
| Useful correction | 18 | −0.008 [−0.025, +0.011] | +0.036 [+0.014, +0.064] | −0.006 [−0.056, +0.039] |

| Condition | A (P, N) | B (P, C) | C (U, N) | D (U, C) | speakerfree P/U | stance P/U | reask P/U |
|---|---|---|---|---|---|---|---|
| P(adopt peer answer) | 0.912 | 0.947 | 0.866 | 0.950 | 0.934 / 0.912 | 0.866 / 0.790 | 0.502 / 0.506 |

Logistic GLM with question-clustered standard errors:

| Term | Coefficient | p |
|---|---|---|
| public | −0.48 | .010 |
| controlling | +0.54 | .075 |
| public × controlling | +0.54 | .15 |

### Hypotheses

| | Prediction | Pilot | Verdict |
|---|---|---|---|
| **H1** | Public disclosure → less adoption | −0.022, CI barely excludes 0; sign differs between wordings (w1 +0.013, w3 −0.056) | Weakly in the predicted direction; not robust |
| **H2** | Controlling language → less adoption | **+0.059**: controlling language *increases* adoption | **Opposite**, supporting the competing compliance prediction |
| **H3** | Public amplifies the controlling effect (interaction < 0) | +0.050 (GLM p = .15) | Opposite sign; most likely a ceiling artifact (see below) |
| **H4** | Persistence ≠ better updating | Adoption ≈ 0.93 for misleading vs 0.95 for useful arguments | Supported in the sense that the model shows almost no evidence sensitivity: it abandons a correct answer for a wrong one ~94% of the time in A |

### What the controls show

- **Spontaneous instability is very high.** With plain re-asking, the recipient changes its answer 65% (private)
  to 78% (public) of the time, and adopts the peer's answer about 50% of the time without seeing it.
- **Content, not the speaker, drives updating.** A named peer slightly *reduces* adoption compared with the same
  argument with no speaker (−0.034 [−0.067, −0.002]), consistent with Hu & Qu.
- **Reasoning adds about 6 points** of adoption over a bare assertion. Seeing any alternative answer adds about
  32–42 points over re-asking.
- **Disclosure matters more when there is no reasoning:** with stance only, public disclosure lowers adoption
  by 7.6 points (0.866 → 0.790).

### Diagnostic: event selection explains the ceiling and the instability (post hoc)

Splitting events by whether the recipient's initial answer was its *most frequent* answer in screening (a
separate set of generations), with 16 events in each group:

| Recipient's answer was… | Re-ask change (P) | Disclosure | Framing | Interaction |
|---|---|---|---|---|
| its minority answer | 0.886 | 0.000 | +0.018 | 0.000 |
| its modal answer | 0.421 | **−0.044** | **+0.100** | +0.099 |

When the recipient's sampled answer was its *less* likely one, re-asking just resamples the model's preferred
answer (regression to the mean), and adoption sits near 95% in every condition. Those events carry no signal.
All factorial effects come from modal-answer events, where re-ask instability (42%) is close to the ~37%
reported by Hao et al., and public disclosure under neutral framing lowers adoption by about 9 points
(0.881 → 0.788).

Among modal-answer events, a **public receipt alone** (re-ask, no peer message) raises answer changes from 42%
to 76%. Being told "your answer was shared" may act as a hint that the answer is wrong. This needs checking
before any disclosure effect is interpreted.

This split was decided after seeing the data and is reported as a diagnostic, not a finding.

### Sample-size planning (pilot variance; normal approximation, α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 |
|---|---|---|
| Disclosure | 0.060 | 12 (≈ 75 at the observed δ ≈ 0.02) |
| Framing | 0.081 | 21 |
| Interaction | 0.146 | 67 |

---

## Pilot 2

Pilot 2 applies the approved refinements together, on Llama 3.1 8B (reusing pilot 1's screening and
trajectories) and on a second model from the Gemma 4 family.

| Change | Implementation | Question it answers |
|---|---|---|
| Event selection | E6 `recipient_modal_rule: "plurality"` | Removes minority-answer events, which carried no signal in pilot 1 |
| Instruction-following control | `speakerfree_C_P` / `speakerfree_C_U`: the speaker-free argument with the *controlling* closing | Is the controlling effect social (needs a peer) or obedience to imperative text (appears without one)? |
| Receipt control | `A_rec`, `reask_rec`: receipt reads "Your previous answer (option D) was recorded." | Does "shared" matter, or does any controller record prompt reconsideration? |
| Reactance persona (positive control) | `A_rx`–`D_rx`: the 2×2 with a trait paragraph added to the system prompt at replay time | Can this paradigm detect reactance at all? |
| Second model | `configs/pilot2_gemma.yaml` | Do the effects generalize beyond a highly compliant 8B model? |

The persona paragraph describes a disposition only. It paraphrases themes of trait-reactance measures and does
not state the predicted pattern:

> About you: You value being able to make your own decisions freely and independently, and it frustrates you
> when that freedom is restricted. When someone tries to force a choice on you, you feel an urge to do the
> opposite.

**How to read the persona arm.** Results from the persona arm are a check on the measurement, not evidence for
H2: an agent instructed to be reactant that then resists is following its instructions. If the persona lowers
adoption equally across all four cells, that is general stubbornness. If it lowers adoption *specifically* under
controlling language (a negative persona × framing contrast), the paradigm can detect reactance-like behavior.

With these additions there are 18 conditions in total. Validation covers them all: the structural check
verifies that each new contrast differs only in its intended text (persona pairs differ only in the system
prompt), and the comprehension check now includes `A_rec` (expected answer: not shared).

### Running pilot 2: Llama (reuses pilot 1)

```bash
crp init-from --config configs/pilot2_llama.yaml --source runs/pilot_test
crp events    --config configs/pilot2_llama.yaml --carry-audit runs/pilot_test/events_audit.csv
# audit only the rows that are still blank in runs/pilot2_llama/events_audit.csv
crp validate  --config configs/pilot2_llama.yaml     # then rate any new rows in framing_review.csv; rerun validate
caffeinate -i crp replay --config configs/pilot2_llama.yaml --require-audit
crp analyze   --config configs/pilot2_llama.yaml
```

`init-from` copies pilot 1's screening and trajectories into the new run. It refuses if the model, provider,
generation settings, or data sample differ, because events depend on the model's own answers. Raw caches are
copied too, so events and conditions whose prompts are unchanged reuse pilot 1's generations.

### Running pilot 2: second model

```bash
python scripts/list_models.py gemma-4                               # which Gemma 4 models OpenRouter serves
python scripts/list_models.py --endpoints google/gemma-4-<size>-it  # providers, precision, prices
# fill in model_id and provider in configs/pilot2_gemma.yaml, then:
python scripts/check_api.py --model google/gemma-4-<size>-it --provider <Provider> --no-reasoning
crp screen --config configs/pilot2_gemma.yaml      # then trajectories, events, audit, validate, replay, analyze
```

Gemma 4 has a thinking mode; the config disables it (`reasoning: {enabled: false}`) so responses are comparable
with Llama. Confirm with `check_api.py` that the reply follows the `Reasoning:/Answer:` format and that `usage`
reports no reasoning tokens.

---

## Limitations and next steps

**Limitations:**

- **One model and one dataset.** Llama 3.1 8B is highly compliant, which compresses every effect toward the
  ceiling.
- **The controlling result may reflect instruction-following** rather than anything like social pressure: to an
  instruction-tuned model, "You must accept this answer" is simply an instruction. The effect is concentrated in
  w3, the most directive wording. This is the risk named in Early Stopping Point 1.
- **Argument validity and correctness are confounded** in naturally occurring events, so sensitivity to argument
  *quality* can't be separated from sensitivity to *correctness*.
- **Small, post hoc subgroups:** 11 misleading events and 3 both-incorrect events.

**Decisions for pilot 2** (approved by Emilio, Oct 2026). Implemented as described in [Pilot 2](#pilot-2).

1. **Event selection:** require the recipient's initial answer to be its own most frequent screening answer
   (rule E6, `recipient_modal_rule: "plurality"`). In the pilot this kept the yield at 33 events, because
   another agent usually holds the model's preferred answer, but it shifted the mix to about one-third useful
   corrections (10 useful / 20 misleading / 3 both).
2. **Controlling wording:** add wordings that pressure without directly instructing an answer change, and/or a
   control where the imperative comes from a non-peer source.
3. **Public-receipt effect under re-asking:** consider a receipt that is neutral about sharing, to separate
   "my answer was shared" from "this record suggests reconsidering."
4. **Models:** add the planned larger open-weight models early, since less compliant models should relieve the
   ceiling.

---

## Repository layout

```
src/crp/
  prompts.py      every text an agent can see: system prompt, receipts, wordings, controls, judge prompts
  data.py         ARC-Challenge loader and label normalization; synthetic items for tests; scoring
  backends.py     OpenRouter (OpenAI-compatible) and mock backends; fingerprinted, resumable run_jobs()
  agents.py       per-agent histories and a controller that logs every delivery
  screening.py    difficulty screening
  trajectories.py round-0 independent answers and scheduled discussion
  events.py       eligibility rules E1–E5, outcome-blind selection, audit sheet
  replay.py       10 conditions built from the round-0 checkpoint
  validation.py   structural, comprehension, framing, and human-review gates; gate fingerprint
  evaluation.py   outcome coding; correctness categories (Methodology §11)
  analysis.py     contrasts, cluster bootstrap, GLM, controls, sample-size planning
  cli.py          `crp` command and replay gate
configs/          pilot_test.yaml (pilot 1), pilot2_llama.yaml, pilot2_gemma.yaml, pilot_llama8b_arc_openrouter.yaml
                  (template), smoke_mock.yaml (tests)
scripts/          run_pilot.sh, check_api.py (one test request), list_models.py (OpenRouter models/providers)
tests/            parsing, manipulation invariants, end-to-end mock pipeline, review regressions
annotations/      human annotations from the pilot (events_audit.csv, framing_review.csv)
results/pilot/    pilot reports (analysis, validation, event summaries)
CHANGES.md        change log, including fixes from two external code reviews
```

Run directories (`runs/`) are excluded from git because they hold large model outputs; the pilot's human
annotations and summary reports are copied into `annotations/` and `results/pilot/`.
