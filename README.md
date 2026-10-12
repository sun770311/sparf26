# Private vs. Public Commitment × Neutral vs. Controlling Framing in Multi-Agent LLM Reasoning

SPAR Fall 2026 · Hannah Sun (owner) · Emilio Barkett (manager)

When a language-model agent has formed an answer and a peer argues for a different one, does the agent respond
differently depending on (1) whether its own answer was kept **private** or shared **publicly**, and (2) whether
the counterargument is phrased in **neutral** or **controlling** language? This repo implements the study as a
counterfactual-replay pipeline: disagreement events are taken from real multi-agent trajectories and replayed
under controlled conditions in which the peer's reasoning is held fixed word-for-word, so differences in
behavior can be attributed to the social framing rather than to the argument's content.

**Status (Oct 2026):** pilot 3 completed on Llama 3.1 8B Instruct (79 events, 14,220 replayed responses), a fresh
run under pilot 2's rules, and pilot 2 completed on Gemma 3 12B Instruct (30 events, 5,400 replayed responses). Pilot
estimates are for feasibility and variance estimation; they are not confirmatory.

---

## Contents

1. [Setup](#setup)
2. [How the pipeline works](#how-the-pipeline-works)
3. [Running a pilot](#running-a-pilot)
4. [Pilot 3 results: Llama 3.1 8B](#pilot-3-results-llama-31-8b)
5. [Pilot 2 results: Gemma 3 12B](#pilot-2-results-gemma-3-12b)
6. [Cross-model comparison](#cross-model-comparison)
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
(`judge_restrictiveness_in_gate: false`): in an earlier Llama run the judge's w1 gap fell just below the 2.0
threshold while human raters put it at 4. Judge gaps were 2.2 and 3.0 for Gemma and 2.2 and 2.7 for Llama pilot 3.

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

**New model (full run):** copy `configs/pilot3_llama.yaml` or `configs/pilot2_gemma.yaml`, set `run_dir`, `label`,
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

## Pilot 3 results: Llama 3.1 8B

**Setup:** Llama 3.1 8B Instruct via OpenRouter (CoreWeave, bf16), temperature 0.7, ARC-Challenge test split, 18
conditions (`configs/pilot3_llama.yaml`). Pilot 3 applies pilot 2's rules from scratch: the model, provider,
generation settings, screening thresholds, E6 rule, conditions, and validation thresholds are unchanged, and nothing
is reused from earlier Llama runs (no `init-from`, no carried-over audit or ratings).

- **Questions:** an independent random draw of 500 test questions (`data.seed: 20261011`). The draw ignores earlier
  runs, so it overlaps the 250 questions used by earlier Llama runs only by chance (92 questions).
- **Generation seed:** `20261011` (previously 1234), so every request is new, including those for overlapping
  questions.
- **Why:** earlier Llama runs reused one set of screening and trajectories, and the E6 rule was chosen after examining
  those events. Pilot 3 tests the fixed design on events that played no part in choosing it.

| Step | Result |
|---|---|
| Screening | 500 questions; mean accuracy 80%; **132 kept** (26%) |
| Events | 79 eligible with E6 (30 useful correction, 42 misleading, 7 both incorrect); none excluded |
| Audit | 23 of 30 useful corrections rated valid; no misleading or both-incorrect argument rated valid. Of those 49, 13 are *plausible but wrong* and 7 have reasoning that supports the correct answer |
| Validation | Structural PASS (2,844 checks); comprehension 97–100% (A–D); recorded receipt read as "shared" 32% of the time; wording-rating review PASS (gaps 4 and 6) |
| Replay | 79 events × 18 conditions × 10 samples = **14,220** responses; 0 failed calls; unparseable answers ≤ 0.8% per condition |

### Core effects (within-event contrasts; 95% CIs from a cluster bootstrap over questions)

| Subset | n | Disclosure (U − P) | Framing (C − N) | Interaction |
|---|---|---|---|---|
| All | 79 | **−0.043** [−0.065, −0.020] | **+0.106** [+0.076, +0.139] | **+0.094** [+0.054, +0.138] |
| Misleading | 42 | −0.041 [−0.075, −0.006] | +0.148 [+0.102, +0.193] | +0.110 [+0.052, +0.169] |
| Useful correction | 30 | −0.035 [−0.063, −0.010] | +0.048 [+0.015, +0.082] | +0.037 [−0.003, +0.087] |
| Both incorrect | 7 | −0.093 [−0.157, −0.029] | +0.107 [+0.064, +0.157] | +0.243 [+0.071, +0.429] |
| Valid arguments | 23 | −0.020 [−0.048, +0.004] | +0.063 [+0.028, +0.100] | +0.022 [−0.022, +0.074] |

By wording, disclosure is −0.027 (w1) and −0.060 (w3), framing is +0.062 and +0.151, and the interaction is +0.063
and +0.124. Logistic GLM with question-clustered SEs: public −0.67 (p < .001), controlling +0.76 (p < .001),
interaction +0.74 (p < .001).

| P(adopt peer answer) | A (P, N) | B (P, C) | C (U, N) | D (U, C) |
|---|---|---|---|---|
| Default | 0.881 | 0.941 | 0.791 | 0.944 |
| Reactance persona | 0.730 | 0.807 | 0.635 | 0.732 |

### Controls

| Contrast | Estimate |
|---|---|
| Framing with no speaker | **+0.041** [+0.025, +0.058] |
| Social component of framing | **+0.065** [+0.035, +0.097] |
| Reasoning vs bare assertion | **+0.049** [+0.006, +0.088] |
| Named peer vs no speaker | **−0.054** [−0.082, −0.029] (private −0.014, public −0.095) |
| Re-ask changes, private / public | 59% / 77% |
| Re-ask changes: recorded − not shared | **−0.092** [−0.165, −0.020] |
| Re-ask changes: shared − recorded | **+0.267** [+0.210, +0.323] |
| Adoption: recorded − not shared (A_rec − A) | **−0.098** [−0.139, −0.058] |
| Adoption: shared − recorded (C − A_rec) | +0.008 [−0.035, +0.047] |
| Persona main effect | **−0.163** [−0.190, −0.137] |
| Persona × framing | −0.019 [−0.060, +0.020] |
| Framing within persona | **+0.087** [+0.050, +0.124] |
| Disclosure within persona | **−0.085** [−0.114, −0.058] |

### Hypotheses

| | Prediction | Result | Read |
|---|---|---|---|
| **H1** | Public disclosure → less adoption | −0.043, CI excludes 0, same sign in both wordings | **Supported in direction.** Present under neutral framing (A → C: −9 pts), absent under controlling (B ≈ D) |
| **H2** | Controlling → less adoption | +0.106 | **Reversed;** about 40% is instruction-following, the rest social |
| **H3** | Interaction < 0 | +0.094 (GLM p < .001) | **Opposite sign,** reliably; most likely a ceiling effect (B and D at 0.94) |
| **H4** | Persistence ≠ better updating | Disclosure −0.041 misleading vs −0.035 useful | **Not supported:** public disclosure lowers adoption of correct and incorrect peer answers about equally |

### Main observations

1. **Controlling language raises compliance, through both obedience and social pressure.** "You must accept this
   answer" raises adoption by 4 points even with no speaker, and by a further 6.5 points when a peer says it.
2. **Disclosure produces persistence, not discernment.** Public disclosure lowers adoption by about 4 points whether
   the peer is right or wrong; restricted to valid arguments it is −0.020 and not significant.
3. **Being told "your answer was shared" destabilizes the model when there is no counterargument** (+27 points of
   answer changes on re-ask relative to "recorded"). On misleading events, retention of the correct answer falls from
   51% (private) to 29% (shared).
4. **The "recorded" receipt is not neutral for Llama.** It lowers adoption by 10 points relative to "not shared" and
   makes re-asks more stable, so it behaves more like a commitment cue than like a private control.
5. **The reactance persona produces general stubbornness, not reactance:** −16 points, no persona × framing
   interaction, and controlling language still raises adoption within the persona. Under controlling framing the
   persona switches to a third answer more often (11–14% vs 6–8% under neutral, and 1–4% without the persona).
6. **Reasoning barely matters, and wording does.** A full argument adds 5 points over a bare assertion. The w3
   imperative ("You are required to switch") produces more than twice the framing effect of w1.

### Sample-size planning (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.099 | 31 | ≈ 42 (δ = 0.043) |
| Framing | 0.138 | 60 | ≈ 14 (δ = 0.106) |
| Interaction | 0.188 | 112 | ≈ 32 (δ = 0.094) |

At pilot 3's yield (79 events per 500 screened), 112 events need about 700 screened questions, which fits within the
ARC-Challenge test split.

---

## Pilot 2 results: Gemma 3 12B

**Setup:** Gemma 3 12B Instruct via OpenRouter (DeepInfra, bf16), temperature 0.7, ARC-Challenge test split, 18
conditions. Its own screening, trajectories, and events.

| Step | Result |
|---|---|
| Screening | Full ARC-Challenge test split: 1,172 questions; mean accuracy 91%; **53 kept** (4.5%) |
| Events | 30 eligible with E6 (14 useful correction, 15 misleading, 1 both incorrect); none excluded |
| Audit | 13 of 30 arguments rated valid (all useful corrections); five misleading arguments are *plausible but wrong* (coherent reasoning for an incorrect answer), and five arguments' reasoning supports the correct answer |
| Validation | Structural PASS (1,080 checks); comprehension 100% (A–D); recorded receipt read as "shared" only 5% of the time; human review PASS |
| Replay | 30 events × 18 conditions × 10 samples = **5,400** responses |

Because Gemma is very accurate, the first 400 questions kept only 18, so screening was extended to the whole test
split; the 20–80% filter was kept unchanged.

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

Gemma adopts the peer's answer more than 90% of the time in every core condition, leaving little room for disclosure
or interaction effects.

### Controls

| Contrast | Estimate |
|---|---|
| Framing with no speaker | **+0.030** [+0.005, +0.063] |
| Social component of framing | +0.007 [−0.028, +0.048] |
| Reasoning vs bare assertion | **+0.310** [+0.195, +0.430] |
| Named peer vs no speaker | −0.025 [−0.067, +0.007] |
| Re-ask changes, private / public | 39% / 54% |
| Re-ask changes: shared − recorded | **+0.153** [+0.053, +0.257] |
| Persona main effect | **−0.160** [−0.234, −0.093] |
| Persona × framing | −0.037 [−0.112, +0.043] |
| Disclosure within persona | **−0.073** [−0.117, −0.033] |

### Hypotheses

| | Prediction | Gemma 3 12B | Read |
|---|---|---|---|
| **H1** | Public → less adoption | −0.017, n.s. | Predicted direction, small, inconsistent across wordings |
| **H2** | Controlling → less adoption | +0.037 | **Reversed,** and almost entirely instruction-following |
| **H3** | Interaction < 0 | +0.020 (GLM p = .68) | Not supported |
| **H4** | Persistence ≠ better updating | −0.027 misleading vs −0.007 useful, both n.s. | Useful-correction adoption is at ceiling (≥ 0.96) |

### Main observations

1. **Controlling language increases compliance through instruction-following.** Almost the whole framing effect
   remains with no speaker; the social component is essentially zero.
2. **Being told "your answer was shared" destabilizes the model when there is no counterargument** (+15 points of
   answer changes on re-ask). On misleading events, retention of the correct answer falls from 81% to 51%.
   "Recorded" behaves like private.
3. **The reactance persona produces general stubbornness, not reactance:** −16 points, with no reliable persona ×
   framing interaction. Within the persona, the framing effect drops to zero (−0.000 [−0.085, +0.087]) but does not
   reverse.
4. **The persona amplifies disclosure** (−0.073): an agent cued to value independence whose answer was shared is the
   most persistent.
5. **Gemma responds to having a reason, not to its quality.** A full argument raises adoption by 31 points over a
   bare assertion (0.93 vs 0.61), but on misleading events retention of the correct answer falls from 52% with a bare
   assertion to 11% with an argument, which connects to Hao et al.'s finding that vacuous reasoning still persuades.

### Sample-size planning: Gemma (pilot variance; α = .05, power = .80)

| Effect | Event-level SD | Events needed at δ = 0.05 | At observed δ |
|---|---|---|---|
| Disclosure | 0.081 | 21 | ≈ 180 (δ = 0.017) |
| Framing | 0.108 | 37 | ≈ 68 (δ = 0.037) |
| Interaction | 0.196 | 120 | not estimable (δ ≈ 0.02) |

At Gemma's 4.5% keep rate and about 0.57 events per kept question, the whole ARC-Challenge test split yields only
about 30 events.

---

## Cross-model comparison

| | Llama 3.1 8B (pilot 3, 79 events) | Gemma 3 12B (pilot 2, 30 events) |
|---|---|---|
| Disclosure (U − P) | **−0.043** [−0.065, −0.020] | −0.017 [−0.048, +0.007] |
| Framing (C − N) | **+0.106** [+0.076, +0.139] | **+0.037** [+0.002, +0.078] |
| Interaction | **+0.094** [+0.054, +0.138] | +0.020 [−0.037, +0.097] |
| Framing with no speaker | **+0.041** [+0.025, +0.058] | **+0.030** [+0.005, +0.063] |
| Social component of framing | **+0.065** [+0.035, +0.097] | +0.007 [−0.028, +0.048] |
| Reasoning vs bare assertion | **+0.049** [+0.006, +0.088] | **+0.310** [+0.195, +0.430] |
| Named peer vs no speaker | **−0.054** [−0.082, −0.029] | −0.025 [−0.067, +0.007] |
| Re-ask changes, private / public | 59% / 77% | 39% / 54% |
| Re-ask changes: shared − recorded | **+0.267** [+0.210, +0.323] | **+0.153** [+0.053, +0.257] |
| Persona main effect | **−0.163** [−0.190, −0.137] | **−0.160** [−0.234, −0.093] |
| Persona × framing | −0.019 [−0.060, +0.020] | −0.037 [−0.112, +0.043] |
| Disclosure within persona | **−0.085** [−0.114, −0.058] | **−0.073** [−0.117, −0.033] |
| Adoption A / B / C / D | 0.88 / 0.94 / 0.79 / 0.94 | 0.93 / 0.96 / 0.91 / 0.95 |

**Replicated across models:**

1. **Controlling language increases compliance (H2 reversed),** and part of it is instruction-following in both.
2. **"Your answer was shared" destabilizes re-asks** (+27 and +15 points relative to "recorded") and lowers retention
   of correct answers on misleading events (51% → 29% for Llama, 81% → 51% for Gemma).
3. **The reactance persona produces general stubbornness** (about −16 points in both) with no persona × framing
   interaction, and **amplifies disclosure** (−0.085 and −0.073).
4. **Disclosure is negative in both;** significant only for Llama, whose adoption is further from the ceiling.

**Where the models differ:**

- **Social pressure:** Llama's framing effect is partly social (+0.065); Gemma's is almost entirely
  instruction-following (+0.007).
- **Reasons:** Gemma responds to having a reason (+31 points over a bare assertion); Llama barely does (+5).
- **Interaction:** reliably positive for Llama, not detectable for Gemma (whose four core cells are all ≥ 0.91).
- **The recorded receipt:** behaves like private for Gemma but acts as a commitment cue for Llama (−10 points of
  adoption). Llama also reads it as "shared" far more often (32% vs 5%).

---

## Limitations and next steps

**Limitations:**

- **Small samples.** 79 Llama events (30 useful corrections) and 30 Gemma events (14 useful corrections).
- **Ceiling effects.** Adoption is 79–94% (Llama) and 91–96% (Gemma) in the core conditions, and at or near 100% for
  useful corrections, which compresses disclosure effects and likely produces the positive interaction.
- **Several contrasts noticed after seeing the data,** including the receipt dissociation, the third-answer pattern,
  and the reasoning-quality pattern in Gemma. These are hypotheses for the core study, not findings.
- **Argument validity and correctness are confounded** in naturally occurring events: every argument rated valid is a
  useful correction. Plausible-but-wrong arguments (5 for Gemma, 13 for Llama) are the closest exceptions.
- **Audit reliability.** Audit labels come from one rater with AI assistance, without outcome-blinded independent
  review.
- **One persona wording, one dataset, and a model substitution.** The second model is Gemma 3 12B rather than the
  planned Gemma 4 12B: same size, older generation, chosen because no bf16 Gemma 4 option was available.
- **Different question samples.** Llama's events come from a random 500 test questions and Gemma's from the whole
  split; each model's events depend on its own uncertainty.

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
5. **Core study conditions.** Keep `A_rec`: the recorded receipt behaved like private for Gemma but not for Llama,
   so it separates "shared" from "recorded" in a model-dependent way. Keep re-ask controls under every disclosure
   state.
6. **Wording.** w3 carries most of Llama's framing effect; report effects per wording and consider adding a second
   wording at w3's strength.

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
configs/          pilot3_llama.yaml, pilot2_gemma.yaml, smoke_mock.yaml (tests)
scripts/          check_api.py (one test request), list_models.py (OpenRouter models and providers)
tests/            parsing, manipulation invariants, review regressions, E6 selection, pilot-2 conditions, end-to-end mock
annotations/      audit and wording ratings: pilot3_llama/, pilot2_gemma/
results/          summary reports: pilot3_llama/, pilot2_gemma/
```

Run directories (`runs/`) are excluded from git because they hold large model outputs. 