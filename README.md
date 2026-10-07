# Private vs. Public Commitment × Neutral vs. Controlling Framing in Multi-Agent LLM Reasoning

SPAR Fall 2026 · Hannah Sun (owner) · Emilio Barkett (manager)

When a language-model agent has formed an answer and a peer argues for a different one, does the agent respond
differently depending on (1) whether its own answer was kept **private** or shared **publicly**, and (2) whether
the counterargument is phrased in **neutral** or **controlling** language? This repo implements the study as a
counterfactual-replay pipeline: disagreement events are taken from real multi-agent trajectories and replayed
under controlled conditions in which the peer's reasoning is held fixed word-for-word, so differences in
behavior can be attributed to the social framing rather than to the argument's content.

**Status (Oct 2026):** pilot 2 completed on Llama 3.1 8B Instruct (32 events, 5,760 replayed responses); pilot 2
on Gemma 3 12B in progress (screening). Pilot 1, which motivated pilot 2's design, is [archived below](#pilot-1-archived).
Pilot estimates are for feasibility and variance estimation; they are not confirmatory.

---

## Contents

1. [Setup](#setup)
2. [How the pipeline works](#how-the-pipeline-works)
3. [Running a pilot](#running-a-pilot)
4. [Pilot 2 results: Llama 3.1 8B](#pilot-2-results-llama-31-8b)
5. [Pilot 2: Gemma 3 12B (in progress)](#pilot-2-gemma-3-12b-in-progress)
6. [Pilot 1 (archived)](#pilot-1-archived)
7. [Limitations and next steps](#limitations-and-next-steps)
8. [Repository layout](#repository-layout)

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
request in a run goes to the same deployment at the same precision. Keep `max_concurrency` at 4–8; higher values
trigger 429 rate-limit errors, which the pipeline retries.

| Model | OpenRouter id | Provider | Precision |
|---|---|---|---|
| Llama 3.1 8B Instruct | `meta-llama/llama-3.1-8b-instruct` | CoreWeave | bf16 |
| Gemma 3 12B Instruct | `google/gemma-3-12b-it` | DeepInfra | bf16 |

The project plan named Gemma 4 12B, which OpenRouter doesn't serve. Gemma 4 31B was tried next, but both of its
bf16 providers were unavailable (one timed out; the other's shared pool was rate-limited), and its other providers
serve fp4, fp8, or an undisclosed precision. Gemma 3 12B matches the planned size and precision but is an older
model generation, with no thinking mode. When choosing a model, check `list_models.py --endpoints <model>` for a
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
  (`recipient_modal_rule: "plurality"`). Pilot 1 showed that recipients holding a minority answer change it on
  plain re-asking about 89% of the time, so their events carry no signal.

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

A model judge also rates each closing sentence's restrictiveness and is reported, but it isn't gated in pilot 2
(`judge_restrictiveness_in_gate: false`). The judged sentences are identical to pilot 1's, and the judge's w1 gap
fluctuates around the 2.0 threshold (2.0, then 1.93), while human raters put it at 4.

### Caching and failures

Raw outputs are appended to `*_raw.jsonl` under a cache key that fingerprints the request, its full message
history, the seed, the sampling settings, and the model and provider. A cached result is reused only on an exact
match. Failed calls are never treated as results: rerunning the same command retries only those calls. Credit,
auth, and endpoint errors (401/402/403/404) stop the run immediately. Progress prints every 256 calls.

---

## Running a pilot

**New model (full run):** copy `configs/pilot2_gemma.yaml`, set `run_dir`, `label`, `model_id`, and the provider,
then:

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

## Pilot 2 results: Llama 3.1 8B

**Setup:** Llama 3.1 8B Instruct via OpenRouter (CoreWeave, bf16), temperature 0.7, ARC-Challenge test split.
Screening and trajectories were reused from pilot 1 (250 questions screened, 59 kept); events were re-selected with
E6.

| Step | Result |
|---|---|
| Events | 33 eligible with E6 (10 useful correction, 20 misleading, 3 both incorrect); 1 excluded in audit → **32** |
| Audit | 9 of 32 peer arguments rated valid (all useful corrections); five misleading arguments' reasoning supports the correct answer |
| Validation | Structural PASS (1,152 checks); comprehension 95–100% (A–D); recorded receipt read as "shared" 38% of the time; human review PASS (gaps 4 and 6) |
| Replay | 32 events × 18 conditions × 10 samples = **5,760** responses (1,500 reused from pilot 1); about $1 |

### Core effects (within-event contrasts; 95% CIs from a cluster bootstrap over questions)

| Subset | n | Disclosure (U − P) | Framing (C − N) | Interaction |
|---|---|---|---|---|
| All | 32 | **−0.033** [−0.056, −0.011] | **+0.099** [+0.067, +0.138] | +0.053 [+0.002, +0.106] |
| Misleading | 20 | −0.035 [−0.065, −0.008] | +0.095 [+0.055, +0.143] | +0.039 [−0.016, +0.091] |
| Useful correction | 9 | +0.000 [−0.033, +0.033] | +0.067 [+0.017, +0.122] | +0.000 [−0.067, +0.067] |

By wording, disclosure is −0.035 (w1) and −0.030 (w3), and framing is +0.084 and +0.114. Logistic GLM with
question-clustered SEs: public −0.38 (p = .005), controlling +0.65 (p = .004), interaction +0.34 (p = .10).

| P(adopt peer answer) | A (P, N) | B (P, C) | C (U, N) | D (U, C) |
|---|---|---|---|---|
| Default | 0.834 | 0.906 | 0.774 | 0.902 |
| Reactance persona | 0.727 | 0.767 | 0.601 | 0.724 |

### Hypotheses

| | Prediction | Result | Read |
|---|---|---|---|
| **H1** | Public disclosure → less adoption | −0.033, CI excludes 0, same sign in both wordings | **Supported in direction.** Present under neutral framing (A → C: −6 pts), absent under controlling (B ≈ D) |
| **H2** | Controlling → less adoption | +0.099 | **Reversed,** robustly; about half is instruction-following (below) |
| **H3** | Interaction < 0 | +0.053 (GLM p = .10) | Opposite sign; most likely a ceiling effect (B and D near 0.90) |
| **H4** | Persistence ≠ better updating | Disclosure −0.035 for misleading vs 0.000 for useful | Public disclosure protected correct answers without blocking corrections (9 useful events) |

### Is the controlling effect social? Partly, at most

| Contrast | Estimate |
|---|---|
| Framing effect with a peer | +0.099 [+0.067, +0.138] |
| Framing effect with no speaker | **+0.052** [+0.023, +0.085] |
| Difference (social component) | +0.047 [−0.002, +0.099] |

"You must accept this answer" raises adoption even when no peer is present, so a substantial part of the effect is
obedience to imperative text. The remaining social component is borderline, and speaker-free conditions start
nearer the ceiling (0.85–0.88), which may compress their framing effect.

### Reactance persona (positive control): stubbornness, not reactance

| Contrast | Estimate |
|---|---|
| Persona main effect (rx − default) | **−0.147** [−0.200, −0.090] |
| Persona × framing | −0.016 [−0.077, +0.040] |
| Framing within persona | +0.083 [+0.030, +0.137] |
| Disclosure within persona | −0.084 [−0.124, −0.043] |

The persona lowers adoption across the board, but controlling language still *raises* adoption within it. Its one
partial reactance-like response: under controlling language it switches to a third answer more often (12–17% vs
about 3%). With this model, the paradigm cannot elicit reactance-like resistance even when instructed, so H2's
reversal reflects the model rather than the measurement.

### Receipt control: "shared" drives instability, not the existence of a record

| Contrast | Estimate |
|---|---|
| Adoption: recorded − not shared (A_rec − A) | −0.023 [−0.076, +0.028] |
| Adoption: shared − recorded (C − A_rec) | −0.037 [−0.093, +0.019] |
| Re-ask changes: recorded − not shared | −0.004 [−0.099, +0.086] |
| Re-ask changes: shared − recorded | **+0.196** [+0.112, +0.281] |

With no peer message, being told the answer was shared raises answer changes by about 20 points, often to a third
answer, and lowers retention of correct answers on misleading events from 65% to 39%. Given a counterargument,
public disclosure instead increases persistence. Publicness is therefore not a single "commitment" effect.

### Other controls

- **Speaker attribution:** a named peer *lowers* adoption compared with the same argument with no speaker
  (−0.059 [−0.099, −0.025]).
- **Reasoning barely matters:** peer argument vs bare assertion is +0.033 [−0.026, +0.090].
- **Instability is lower than in pilot 1:** re-ask changes are 47% (private) and 66% (public), vs 65% and 78%.

### Sample-size planning (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.070 | 16 | ≈ 37 (δ = 0.033) |
| Framing | 0.102 | 33 | ≈ 9 (δ = 0.099) |
| Interaction | 0.149 | 70 | ≈ 62 (δ = 0.053) |

About 70–100 events per model would cover all three. Yield depends on the model: for Llama (≈ 33 events per 250
screened), that is 530–760 screened questions, which fits within the ARC-Challenge test split. A more accurate
model needs far more: at Gemma 3 12B's 4.5% keep rate, 70–100 events would need roughly 2,500–3,500 screened
questions, beyond the test split, so the core study will likely need ARC's train and validation splits as well.

---

## Pilot 2: Gemma 3 12B (in progress)

Full run with its own screening, trajectories, and events (`configs/pilot2_gemma.yaml`): DeepInfra, bf16, same
generation settings, screening thresholds, event rule, and 18 conditions as the Llama run.

**Screening.** Gemma 3 12B is much more accurate on ARC-Challenge than Llama, so far fewer questions fall in the
20–80% range:

| | Llama 3.1 8B | Gemma 3 12B (first 400) |
|---|---|---|
| Mean accuracy | 81% | 91% |
| Too easy (> 80%) | 68% | 89% |
| Kept (20–80%) | 59 of 250 (24%) | 18 of 400 (4.5%) |

To reach an event count comparable to Llama's, screening was extended to the full ARC-Challenge test split
(`n_screen` larger than the split, about 1,170 questions; the first 400 were reused from cache). The difficulty
filter was kept at 20–80% so both models are selected the same way. Llama's events come from a random 250
questions and Gemma's from the whole split; since each model's events depend on its own uncertainty, this doesn't
affect the comparison of effects.

---

## Pilot 1 (archived)

Pilot 1 used the original design: 10 conditions, events selected without E6, and the original receipt wording.
Its full results are in `results/pilot1_llama/` and its annotations in `annotations/pilot1_llama/`; its config is
`configs/archive/pilot1_llama.yaml`. It is kept because it is the evidence for every design change in pilot 2.

| Pilot 1 finding | Pilot 2 change |
|---|---|
| Adoption 87–95% in all core conditions; re-ask changed the answer 65–78% of the time | — |
| Minority-answer recipients changed on re-ask 89% of the time and carried no factorial signal (post-hoc split by screening answers) | Event rule E6 |
| Controlling language increased adoption (+0.059), concentrated in the most directive wording | Instruction-following control |
| A public receipt alone raised answer changes from 42% to 76% (modal-answer events) | Receipt control |
| An 8B model may be too compliant to show reactance in any condition | Reactance persona (positive control); second model |
| During validation, the original receipt was misread in ~12% of public trials | Clearer receipt wording |
| Wording pair w2 had a restrictiveness gap below threshold | w2 dropped before any replay |

Pilot 1 headline effects (32 events, 3,200 responses): disclosure −0.022 [−0.042, −0.002] with opposite signs
across wordings; framing +0.059 [+0.034, +0.089]; interaction +0.050 [0.000, +0.100].

---

## Limitations and next steps

**Limitations:**

- **Small samples.** 32 events per model; 9 useful corrections in pilot 2 Llama.
- **Several contrasts noticed after seeing the data,** including the third-answer pattern and the dissociation in
  the receipt results. These are hypotheses for the core study, not findings.
- **Argument validity and correctness are confounded** in naturally occurring events.
- **One persona wording** and one dataset.
- **Model substitution.** The second model is Gemma 3 12B rather than the planned Gemma 4 12B: same size, older
  generation, chosen because no bf16 Gemma 4 option was available.

**Next steps:**

1. **Gemma 3 12B pilot 2.** Gemma is much more accurate than Llama on ARC. Is it also less compliant? Does it show
   a smaller or negative framing effect, or a reactance-like persona pattern?
2. **Pre-registration before the core study.** Hypotheses with H2 two-sided (compliance as the observed pilot
   direction) and the speaker-free controlling contrast as a primary test; H3 on the logit scale; the E6 selection
   rule; exclusion rules; and sample sizes from the table above.
3. **Dataset expansion.** Add ARC-Challenge's train and validation splits to the loader; more accurate models leave
   too few uncertain questions in the test split alone.
4. **Core study conditions.** Consider dropping `A_rec` (the recorded receipt behaved like private) while keeping
   re-ask controls under every disclosure state.

---

## Repository layout

```
src/crp/
  prompts.py      every text an agent can see: system prompt, receipts, wordings, controls, persona, judge prompts
  data.py         ARC-Challenge loader and label normalization; synthetic items for tests; scoring
  backends.py     OpenRouter (OpenAI-compatible) and mock backends; fingerprinted, resumable run_jobs()
  agents.py       per-agent histories and a controller that logs every delivery
  screening.py    difficulty screening
  trajectories.py round-0 independent answers and scheduled discussion
  events.py       eligibility rules E1–E6, outcome-blind selection, dry-run preview, audit sheet and carry-over
  replay.py       18 conditions built from the round-0 checkpoint
  validation.py   structural, comprehension, framing, and human-review checks; gate fingerprint
  evaluation.py   outcome coding; correctness categories (Methodology §11)
  analysis.py     contrasts, cluster bootstrap, GLM, controls, pilot-2 tests, sample-size planning
  cli.py          `crp` command, replay gate, init-from
configs/          pilot2_llama.yaml, pilot2_gemma.yaml, smoke_mock.yaml (tests), archive/pilot1_llama.yaml
scripts/          check_api.py (one test request), list_models.py (OpenRouter models and providers)
tests/            parsing, manipulation invariants, review regressions, E6 selection, pilot-2 conditions, end-to-end mock
annotations/      human annotations: pilot1_llama/, pilot2_llama/
results/          summary reports: pilot1_llama/, pilot2_llama/
CHANGES.md        change log, including fixes from two external code reviews
```

Run directories (`runs/`) are excluded from git because they hold large model outputs. Keep `runs/pilot_test/`
(pilot 1) on disk: pilot 2 Llama's screening and trajectories were copied from it.
