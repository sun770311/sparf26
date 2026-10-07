# Changes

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
