# Annotation archives

The `pilot_llama/`, `pilot_gemma/`, and `pilot_qwen/` directories contain the earlier ARC pilot audits.
HotpotQA records are stored separately:

- [Llama](pilot_hotpot_llama/)
- [Gemma](pilot_hotpot_gemma/)
- [Qwen](pilot_hotpot_qwen/)
- [Shared HotpotQA curation v1](hotpot_curated_v1/)

## Per-model HotpotQA records

| File | Contents |
|---|---|
| `events_audit.csv` | Original event audit sheet, including argument-validity decisions, exclusions, and notes |
| `framing_review.csv` | Original message pairs and confirmed content/restrictiveness ratings |
| `hotpot_item_review.csv` | Original item-review sheet, including per-run question exclusions and reasons |
| `answer_review_compact.csv` | Every answer pair, its original judge decision/reason, effective decision, review decision/reason, reviewer, stage membership, and review status |
| `answer_review_items.jsonl` | Question and gold answer for each reviewed item, with a checksum of its ordered context |
| `question_selection.csv` | The exact screened question IDs and group assignments, in screening order, with screening, round-0, event, replay, and item-exclusion flags |
| `answer_review_applied_*.json` | Review fingerprints and scoring provenance saved by each pipeline stage |
| `export_manifest.json` | Exported-file checksums, source-file checksums, review counts, and selection counts |

The compact answer-review CSV retains unreviewed pairs as well as reviewed pairs. Blank review fields
remain blank; uncertainty and outstanding flags are preserved. In the current snapshot, Llama has
138 unreviewed flagged pairs from the newly replayed Axess question. Gemma and Qwen have none.
An export records the existing judgments; it does not complete or alter them.

The original `answer_review.csv` repeats the full question and ten-paragraph context for every pair.
The compact version omits those two columns. Recover the question from `answer_review_items.jsonl`
and the ordered context from the source HotpotQA dataset by matching `item_id` to the dataset's `_id`.
Verify the context checksum before joining it back. The checksum is SHA-256 of
`json.dumps(context, ensure_ascii=False, sort_keys=True).encode()`; the order of paragraphs and
sentences is significant. The exporter verifies exact reconstruction of every original review row,
recomputes each context-bound `review_id`, and checks the active-review fingerprint.

**These compact files are audit archives, not direct inputs to `crp rescore`.** To reuse a review sheet,
restore the `question` and `context` columns, use the field order defined by
`crp.answer_review.FIELDS`, and write it to the intended run's `answer_review.csv`. Then follow the
normal review/rescore workflow. This archive omits model-response caches and does not by itself
reproduce generations or resume API requests.

Question-selection flags record distinct stages rather than claiming every screened or candidate item
was included in analysis. `event_candidate` includes audit-excluded events; `event_included` applies
both event and item exclusions. `replayed` records saved responses, including any later excluded from
analysis. Consult `results/pilot_hotpot_*/analysis.json` for usable analysis counts. Llama's item-review
sheet covers the full 5,422-item eligible pool; its screened sample, like the other models', has 1,200 items.

## Shared curation records

The shared archive preserves the classification and eligibility decision for every one of the
7,345 ten-paragraph candidates, including the 5,422 eligible questions, before the 200-per-group
pilot sample was drawn.

| File | Contents |
|---|---|
| `candidate_index.jsonl` | Candidate ID, question, gold answer, original type/level/supporting facts, context checksum, assigned group, and eligibility |
| `curation_decisions.jsonl` | Original classification, quality flags, status, eligibility, supported answer, and decision reason for every candidate |
| `curation_prompt.txt` | Exact frozen curation prompt |
| `config.yaml` | Original resolved configuration from the frozen curation |
| `curation_summary.json` | Pool counts, group counts, rejection diagnostics, and judge settings |
| `dataset_manifest.json` | Original dataset source, checksum, license, and selection metadata |
| `dataset_source.json` | Download/conversion source receipt, when available locally |
| `manifest_curate_*.json` | Original curation command and configuration provenance |
| `shared_manifest.json` | Original full-freeze manifest, including hashes of the large local artifacts |
| `export_manifest.json` | Checksums of the tracked archive and an explicit list of omitted full-freeze files |

`shared_manifest.json` is preserved verbatim as the identity of the original freeze. Some files it
references—full candidate/curated items with passages and raw curation responses—remain local under
the ignored `data/hotpot_curated/v1/` directory. The compact archive is therefore **not a drop-in
replacement for that directory** in `data.curated_dir`. Its own `export_manifest.json` describes
which files are actually present. Original HotpotQA material retains the CC BY-SA 4.0 license
recorded in the dataset manifest.

## Refreshing the archives

From the repository root, with the project installed and the original run/frozen-curation artifacts present:

```bash
python scripts/export_hotpot_annotations.py
```

This command refreshes the four HotpotQA annotation directories without modifying source runs,
judgments, results, or the frozen curation. It makes no model requests. Checksums, unique IDs,
candidate/decision coverage, eligibility counts, selection membership, review identities, and the
compact-review round trip are checked during export. Refresh the matching results snapshots separately
after rescoring or analysis changes; archive manifests identify the source analysis and validation files
by checksum.
