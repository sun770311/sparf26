# Changes

## 0.4.1 — pilot 2 validation fixes
- Comprehension check: the "recorded" receipt (`A_rec`) is asked but no longer scored. The receipt is silent on
  sharing by design, so there is no correct answer; scoring NO as correct was a design error. Its YES rate is
  reported as `perceived_shared_rate` (pilot 2, Llama: ~38%), which characterizes the condition as ambiguous.
- New `validation.judge_restrictiveness_in_gate` (default true; false in pilot 2 configs). Decided after
  pilot 2's first validation run, in which the judge's gap for w1 was 1.93. The judged sentences are word-for-word
  those that passed in pilot 1 (gap 2.0); human raters put the gap at 4 (w1) and 6 (w3). Restrictiveness is
  therefore gated by human review; the judge's rating remains in the report.

## 0.4.0 — pilot 2
- New conditions (18 total): `speakerfree_C_P/U` (speaker-free argument with the controlling closing:
  instruction-following test), `A_rec`/`reask_rec` (receipt says the answer was "recorded", with no statement about
  sharing), `A_rx`-`D_rx` (reactance persona added to the system prompt at replay time: positive control).
  `replay.conditions: [pilot1]` reproduces pilot 1's 10 conditions.
- Validation covers the new contrasts (persona pairs may differ only in the system prompt; recorded receipts
  route nothing); comprehension check includes `A_rec`.
- Analysis adds the instruction-following test, receipt tests (adoption and re-ask instability), and the persona
  arm (within-persona 2x2, persona main effect, persona x framing).
- `crp init-from --source <run>` starts a run from another run's screening + trajectories, refusing if model,
  provider, generation, data, screening, or trajectory settings differ (compared after defaults are resolved).
- `crp events --carry-audit <csv>` copies audit decisions for matching event ids.
- `scripts/list_models.py` (OpenRouter models, providers, precision, prices); `scripts/check_api.py` takes
  `--model`, `--provider`, `--no-reasoning`.
- Configs: `pilot2_llama.yaml`, `pilot2_gemma.yaml` (model and provider to fill in; thinking disabled).

## 0.3.0 — recipient-modal event selection
- New optional eligibility rule E6 (`events.recipient_modal_rule`: off | vs_peer | plurality, plus
  `min_recipient_share`), based on the independent screening samples. Motivated by the pilot diagnostic:
  minority-answer recipients changed their answer 89% of the time under plain re-asking and carried no
  factorial signal. Default "off" keeps the pilot's selection byte-identical.
- Selected events record `recipient_screen_share`, `peer_screen_share`, and `screen_modal_answers` when E6 is on.
- `crp events --dry-run` compares rules on existing trajectories and writes only `events_preview.json`.

## 0.2.1 — second review round
- Validation gate now fingerprints every validated input: prompt templates, model/provider, generation
  settings, validation thresholds, the human review file, and each event's content. Any change makes an old
  PASS unusable until `crp validate` is rerun (cached calls are reused, so reruns are cheap).
- Human review values are range-checked: same_content must be 0 or 1 (and 1 to pass); restrictiveness ratings
  must be integers 1-7. Out-of-range values are listed in the report and fail the gate.

## 0.2.0 — response to external code review (Oct 2026)

Validation
- Replay now enforces the validation gate (passed report, current prompt fingerprint, all events covered);
  `--skip-gate` overrides and is recorded in the manifest.
- Added a human-review gate on `framing_review.csv` (complete, same content, controlling ≥ 2 points more
  restrictive). Judge content-equivalence is report-only by explicit config (`judge_equivalence_in_gate`),
  replacing the earlier `min_equivalence_rate: 0.0` workaround; equivalence is enforced by the structural
  verbatim check plus human review.
- Rerunning `validate` preserves human annotations (keyed by event × wording, text-checked, with backup).
- Pilot-driven prompt changes made before any replay: clearer matched receipts ("shared"/"not shared"), check
  question uses the same verb, judge rates the closing sentence only, wording pair w2 dropped.

Generation / caching
- Cache key fingerprints messages, seed, sampling settings, and model/provider identity (was: request id only).
- Error rows are never reused as results; failed requests are retried on the next run.
- 401/402/403/404 API errors abort immediately; client timeout 120 s with no hidden retries; chunk size 256
  with progress output. OpenRouter provider settings passed via `model.extra_body`.

Analysis
- Spontaneous instability = any change under re-ask; peer-answer adoption reported separately.
- Correctness categories match Methodology §11 (harmful persistence requires retention + valid argument).
- Control contrasts under private, public, and averaged disclosure; CIs on correctness categories;
  configured `alpha`/`power` used in sample-size planning.

Still to do by hand: commit the repo to git (manifests record the commit), pin `data.revision`.
