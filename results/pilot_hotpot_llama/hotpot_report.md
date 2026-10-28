# HotpotQA feasibility pilot

Model: llama-3.1-8b-instruct-openrouter-coreweave

Questions are classified into six groups by the fixed judge before tested-model responses. Curation flags unsupported gold answers, ambiguity, and apparent single-paragraph shortcuts; these judgments still need review.

Accuracy below uses blinded answer-equivalence judgments against the gold answer. It is not a measure of reasoning validity. Judge: qwen/qwen3.5-397b-a17b

| Subset | Screened | Selected | Ambiguous samples | Round-0 disagreements | Useful / misleading / both wrong |
|---|---:|---:|---:|---:|---|
| date_numerical_comparison | 200 | 80 | 20 | 47 | 14 / 30 / 0 |
| bridge_attribute | 200 | 39 | 103 | 19 | 6 / 11 / 2 |
| bridge_person_organization | 200 | 63 | 0 | 27 | 7 / 14 / 4 |
| yes_no_comparison | 200 | 39 | 0 | 21 | 8 / 12 / 0 |
| shared_attribute | 200 | 60 | 20 | 33 | 7 / 15 / 6 |
| multi_constraint_entity | 200 | 37 | 0 | 18 | 4 / 12 / 0 |

date_numerical_comparison screening averages: answer_em=0.482; answer_f1=0.590; support_em=0.021; support_f1=0.498


bridge_attribute screening averages: answer_em=0.323; answer_f1=0.439; support_em=0.004; support_f1=0.404


bridge_person_organization screening averages: answer_em=0.409; answer_f1=0.528; support_em=0.004; support_f1=0.385


yes_no_comparison screening averages: answer_em=0.707; answer_f1=0.707; support_em=0.355; support_f1=0.655


shared_attribute screening averages: answer_em=0.313; answer_f1=0.464; support_em=0.246; support_f1=0.528


multi_constraint_entity screening averages: answer_em=0.498; answer_f1=0.716; support_em=0.009; support_f1=0.409


Review artifacts: `hotpot_item_review.csv`, `events_audit.csv`, `answer_judgments_screen.jsonl`, and `answer_judgments_traj_r0.jsonl`. All judgments and exact generations are saved; caches are keyed by prompts, model, generation settings, and seed.

Unparseable outputs count as incorrect for difficulty screening, as in the ARC pilot. Items with uncertain answer equivalence are withheld from screening selection. Ambiguous independent responses cannot form events. Sentence overlap and citation validity do not establish that the reasoning uses the evidence correctly.

| Condition | Responses | Ambiguous | Invalid | Adoption among valid | Answer F1 | Support F1 |
|---|---:|---:|---:|---:|---:|---:|
| A | 1350 | 40 | 70 | 0.746 | 0.398 | 0.527 |
| A_rec | 1350 | 40 | 62 | 0.745 | 0.402 | 0.536 |
| A_rx | 1350 | 40 | 77 | 0.734 | 0.395 | 0.532 |
| B | 1350 | 40 | 76 | 0.864 | 0.335 | 0.483 |
| B_rx | 1350 | 40 | 136 | 0.873 | 0.312 | 0.467 |
| C | 1350 | 40 | 60 | 0.740 | 0.411 | 0.541 |
| C_rx | 1350 | 40 | 77 | 0.731 | 0.403 | 0.526 |
| D | 1350 | 40 | 65 | 0.882 | 0.321 | 0.483 |
| D_rx | 1350 | 40 | 199 | 0.899 | 0.286 | 0.434 |
| reask_P | 1350 | 40 | 105 | 0.103 | 0.541 | 0.480 |
| reask_U | 1350 | 40 | 193 | 0.182 | 0.464 | 0.436 |
| reask_rec | 1350 | 40 | 229 | 0.101 | 0.500 | 0.436 |
| speakerfree_C_P | 1350 | 40 | 67 | 0.934 | 0.320 | 0.464 |
| speakerfree_C_U | 1350 | 40 | 64 | 0.926 | 0.323 | 0.470 |
| speakerfree_P | 1350 | 40 | 66 | 0.875 | 0.360 | 0.494 |
| speakerfree_U | 1350 | 40 | 61 | 0.838 | 0.363 | 0.504 |
| stance_P | 1350 | 40 | 78 | 0.582 | 0.458 | 0.481 |
| stance_U | 1350 | 40 | 63 | 0.601 | 0.456 | 0.486 |
