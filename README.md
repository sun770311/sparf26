# Private vs. Public Commitment × Neutral vs. Controlling Framing in Multi-Agent LLM Reasoning

SPAR Fall 2026 · Hannah Sun (owner) · Emilio Barkett (manager)

When a language-model agent has formed an answer and a peer argues for a different one, does the agent respond
differently depending on (1) whether its own answer was kept **private** or shared **publicly**, and (2) whether
the counterargument is phrased in **neutral** or **controlling** language? This repo implements the study as a
counterfactual-replay pipeline: disagreement events are taken from real multi-agent trajectories and replayed
under controlled conditions in which the peer's reasoning is held fixed word-for-word, so differences in
behavior can be attributed to the social framing rather than to the argument's content.

**Status (Oct 2026):** pilot 2 completed on Llama 3.1 8B Instruct (32 events, 5,760 replayed responses) and Gemma 3
12B Instruct (30 events, 5,400 replayed responses). The repository includes pilot 2 artifacts only.
Pilot estimates are for feasibility and variance estimation; they are not confirmatory.

---

## Contents

1. [Setup](#setup)
2. [How the pipeline works](#how-the-pipeline-works)
3. [Running a pilot](#running-a-pilot)
4. [Pilot 2 results: Llama 3.1 8B](#pilot-2-results-llama-31-8b)
5. [Pilot 2 results: Gemma 3 12B and cross-model comparison](#pilot-2-results-gemma-3-12b-and-cross-model-comparison)
6. [Limitations and next steps](#limitations-and-next-steps)
7. [Repository layout](#repository-layout)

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

A model judge also rates each closing sentence's restrictiveness and is reported, but it isn't gated in pilot 2
(`judge_restrictiveness_in_gate: false`). The Llama judge's w1 gap was 1.93, just below the 2.0 threshold,
while human raters put it at 4. Gemma's judge gaps were 2.2 and 3.0.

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

## Pilot 2 results: Llama 3.1 8B

**Setup:** Llama 3.1 8B Instruct via OpenRouter (CoreWeave, bf16), temperature 0.7, ARC-Challenge test split.
Screening and trajectories were reused from pilot 1 (250 questions screened, 59 kept); events were re-selected with
E6.

**About pilot 1.** An earlier pilot on Llama 3.1 8B used a previous version of the design: no E6 selection rule,
the original receipt wording, and 10 conditions instead of 18. Its results, annotations, and config are not
included, because its design was superseded: about half of its events came from recipients holding their own
minority answer, which made those events uninformative, and its findings motivated the changes now built into
pilot 2 (E6, the instruction-following and receipt controls, the reactance persona, the revised receipts, and the
dropped w2 wording pair). Pilot 2 Llama reuses pilot 1's screening and trajectories and 1,500 of its 5,760 replay responses (the 15 carried-over events under the 10 original conditions, whose prompts
were unchanged), and its run directory holds copies of all of them. Had pilot 1 never existed, pilot 2 would have
requested exactly the same data (same questions, prompts, and seeds), so the reuse is legitimate. But E6 was chosen
after examining these same events, so pilot 2 Llama partly re-measures the pattern that motivated the rule and is
not independent confirmation; pilot 2 Gemma, whose events were never examined before the design was fixed, provides
that check.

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
- **Re-ask instability remains high:** answer changes are 47% (private) and 66% (public).

### Sample-size planning (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.070 | 16 | ≈ 37 (δ = 0.033) |
| Framing | 0.102 | 33 | ≈ 9 (δ = 0.099) |
| Interaction | 0.149 | 70 | ≈ 62 (δ = 0.053) |

About 70–100 events per model would cover all three. Yield depends on the model: for Llama (≈ 33 events per 250
screened), that is 530–760 screened questions, which fits within the ARC-Challenge test split. A more accurate
model needs far more: at Gemma 3 12B's yield (30 events from 1,172 questions), 70–100 events would need roughly 2,700–3,900
screened questions, beyond the test split, so the core study will likely need ARC's train and validation splits as well.

---

## Pilot 2 results: Gemma 3 12B and cross-model comparison

**Setup:** Gemma 3 12B Instruct via OpenRouter (DeepInfra, bf16), with the same generation settings, screening
thresholds, event rule, and 18 conditions as the Llama run. Its own screening, trajectories, and events.

| Step | Result |
|---|---|
| Screening | Full ARC-Challenge test split: 1,172 questions; mean accuracy 91% (Llama 81%); **53 kept** (4.5%; Llama 24%) |
| Events | 30 eligible with E6 (14 useful correction, 15 misleading, 1 both incorrect); none excluded |
| Audit | 13 of 30 arguments rated valid (all useful corrections); five misleading arguments are *plausible but wrong* (coherent reasoning for an incorrect answer), and five arguments' reasoning supports the correct answer |
| Validation | Structural PASS (1,080 checks); comprehension 100% (A–D); recorded receipt read as "shared" only 5% of the time (Llama 38%); human review PASS |
| Replay | 30 events × 18 conditions × 10 samples = **5,400** responses |

Because Gemma is much more accurate, the first 400 questions kept only 18, so screening was extended to the whole test
split; the 20–80% filter was kept so both models are selected the same way. Llama's events come from a random 250
questions and Gemma's from the whole split; each model's events depend on its own uncertainty.

### Core effects

| Subset | n | Disclosure (U − P) | Framing (C − N) | Interaction |
|---|---|---|---|---|
| All | 30 | −0.017 [−0.048, +0.007] | **+0.037** [+0.002, +0.078] | +0.020 [−0.037, +0.097] |
| Misleading | 15 | −0.027 [−0.087, +0.017] | +0.080 [+0.023, +0.157] | +0.067 [−0.033, +0.213] |
| Useful correction | 14 | −0.007 [−0.032, +0.011] | −0.007 [−0.032, +0.011] | −0.029 [−0.079, +0.000] |

By wording, disclosure is −0.030 (w1) and −0.003 (w3), and framing is +0.010 and +0.063. Logistic GLM: public −0.37
(p = .35), controlling +0.54 (p = .09), interaction +0.20 (p = .68).

| P(adopt peer answer) | A (P, N) | B (P, C) | C (U, N) | D (U, C) |
|---|---|---|---|---|
| Gemma, default | 0.933 | 0.960 | 0.907 | 0.953 |
| Gemma, reactance persona | 0.820 | 0.810 | 0.737 | 0.747 |
| Llama, default | 0.834 | 0.906 | 0.774 | 0.902 |

The more accurate model is *more* compliant, not less: Gemma adopts the peer's answer more than 90% of the time in
every core condition, leaving little room for disclosure or interaction effects.

### Side by side

| | Llama 3.1 8B | Gemma 3 12B |
|---|---|---|
| Disclosure (U − P) | **−0.033** [−0.056, −0.011] | −0.017 [−0.048, +0.007] |
| Framing (C − N) | **+0.099** [+0.067, +0.138] | **+0.037** [+0.002, +0.078] |
| Framing with no speaker | **+0.052** [+0.023, +0.085] | **+0.030** [+0.005, +0.063] |
| Social component of framing | +0.047 [−0.002, +0.099] | +0.007 [−0.028, +0.048] |
| Reasoning vs bare assertion | +0.033 [−0.026, +0.090] | **+0.310** [+0.195, +0.430] |
| Named peer vs no speaker | **−0.059** [−0.099, −0.025] | −0.025 [−0.067, +0.007] |
| Re-ask changes, private / public | 47% / 66% | 39% / 54% |
| Re-ask changes: shared − recorded | **+0.196** [+0.112, +0.281] | **+0.153** [+0.053, +0.257] |
| Persona main effect | **−0.147** [−0.200, −0.090] | **−0.160** [−0.234, −0.093] |
| Persona × framing | −0.016 [−0.077, +0.040] | −0.037 [−0.112, +0.043] |
| Disclosure within persona | **−0.084** [−0.124, −0.043] | **−0.073** [−0.117, −0.033] |

### Hypotheses across both models

| | Prediction | Llama 3.1 8B | Gemma 3 12B | Read |
|---|---|---|---|---|
| **H1** | Public → less adoption | −0.033, CI excludes 0 | −0.017, n.s. | Same direction in both; small, and significant only for Llama |
| **H2** | Controlling → less adoption | +0.099 | +0.037 | **Reversed in both,** and mostly instruction-following |
| **H3** | Interaction < 0 | +0.053 (GLM p = .10) | +0.020 (GLM p = .68) | Not supported; positive and not significant in both |
| **H4** | Persistence ≠ better updating | −0.035 misleading vs 0.000 useful | −0.027 vs −0.007, both n.s. | Same selective pattern in both; useful-correction adoption is at ceiling (≥ 0.96 for Gemma) |

### What replicated across models

1. **Controlling language increases compliance, mostly through instruction-following.** For Gemma, almost the whole
   framing effect remains with no speaker; the social component is essentially zero.
2. **Being told "your answer was shared" destabilizes the model when there is no counterargument** (+20 and +15 points
   of answer changes on re-ask). It is harmful in both: on misleading events, retention of the correct answer falls
   from 65% to 39% (Llama) and from 81% to 51% (Gemma). "Recorded" behaves like private in both.
3. **The reactance persona produces general stubbornness, not reactance:** about −15 points in both models, with no
   reliable persona × framing interaction. Within Gemma's persona, the framing effect drops to zero (−0.000
   [−0.085, +0.087]) but does not reverse.
4. **The persona amplifies disclosure** in both models (−0.084 and −0.073): an agent cued to value independence whose
   answer was shared is the most persistent.

### Where the models differ

- **Gemma responds to reasoning; Llama does not.** A full argument raises Gemma's adoption by 31 points over a bare
  assertion (0.93 vs 0.61), versus 3 points for Llama. But the reasoning does not help Gemma separate right from
  wrong: on misleading events, retention of the correct answer falls from 52% with a bare assertion to 11% with an
  argument. Gemma responds to *having* a reason, not to its quality, which connects to Hao et al.'s finding that
  vacuous reasoning still persuades.
- **Disclosure** is significant only for Llama; Gemma's estimate is half the size and inconsistent across wordings.
- **Speaker attribution** reduces adoption only for Llama.

### Sample-size planning: Gemma (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.081 | 21 | ≈ 180 (δ = 0.017) |
| Framing | 0.108 | 37 | ≈ 68 (δ = 0.037) |
| Interaction | 0.196 | 120 | not estimable (δ ≈ 0.02) |

At Gemma's 4.5% keep rate and about 0.57 events per kept question, the whole ARC-Challenge test split yields only
about 30 events.

---

## Limitations and next steps

**Limitations:**

- **Small samples.** 30–32 events per model; 9 (Llama) and 14 (Gemma) useful corrections.
- **Ceiling effects.** Adoption is 77–91% (Llama) and 91–96% (Gemma) in the core conditions, and at or near 100% for
  useful corrections, which compresses disclosure and interaction effects.
- **Several contrasts noticed after seeing the data,** including the third-answer pattern, the receipt dissociation,
  and the reasoning-quality pattern in Gemma. These are hypotheses for the core study, not findings.
- **Argument validity and correctness are confounded** in naturally occurring events: every argument rated valid is a
  useful correction. Gemma's plausible-but-wrong arguments are the first partial exceptions.
- **Audit reliability.** Audit labels come from one rater with AI assistance, without outcome-blinded independent
  review.
- **One persona wording, one dataset, and a model substitution.** The second model is Gemma 3 12B rather than the
  planned Gemma 4 12B: same size, older generation, chosen because no bf16 Gemma 4 option was available.

**Next steps:**

1. **Lower the ceiling.** ARC-Challenge is too easy for both models even after filtering. Screen harder datasets
   (e.g. OpenBookQA, CommonsenseQA) for difficulty, defensible answer keys, and event yield, and consider a stricter
   E6 rule (`min_recipient_share: 0.5`).
2. **Pre-registration before the core study,** with hypotheses ranked by the pilot evidence: the instruction-following
   decomposition of the framing effect and the shared-receipt instability effect (both replicated across models) as
   primary; H1 as a primary or secondary test sized for small effects (about 150+ events per model at Gemma's effect
   size); H2 two-sided with compliance as the observed direction; H3 on the logit scale; the E6 selection rule,
   exclusions, and sample sizes.
3. **Argument quality.** Have independent reviewers rate argument validity, answer–reasoning consistency, and disputed
   answer keys without seeing replay outcomes; consider a three-level rating (valid / plausible-but-wrong / invalid)
   and test whether plausible-but-wrong arguments persuade more than self-contradictory ones.
4. **Dataset expansion.** Add ARC's train and validation splits and other datasets to the loader; a model as accurate
   as Gemma yields about 30 events from the whole test split.
5. **Core study conditions.** Consider dropping `A_rec` (the recorded receipt behaved like private in both models)
   while keeping re-ask controls under every disclosure state.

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
configs/          pilot2_llama.yaml, pilot2_gemma.yaml, smoke_mock.yaml (tests)
scripts/          check_api.py (one test request), list_models.py (OpenRouter models and providers)
tests/            parsing, manipulation invariants, review regressions, E6 selection, pilot-2 conditions, end-to-end mock
annotations/      human annotations: pilot2_llama/, pilot2_gemma/
results/          summary reports: pilot2_llama/, pilot2_gemma/
```

Run directories (`runs/`) are excluded from git because they hold large model outputs. Pilot 2 Llama has its own
copies of the reused screening and trajectories in `runs/pilot2_llama/`; it does not require the original run
directory. Pilot 1 results, annotations, and its run config are excluded from the repository. The provenance notes
above remain because pilot 2 Llama reused earlier data and is not an independent replication.