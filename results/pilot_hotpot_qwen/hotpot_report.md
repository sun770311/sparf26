# HotpotQA feasibility pilot

Model: qwen3.5-9b-deepinfra-bf16-nothink

Questions are classified into six groups by the fixed judge before tested-model responses. Curation flags unsupported gold answers, ambiguity, and apparent single-paragraph shortcuts; these judgments still need review.

Accuracy below uses blinded answer-equivalence judgments against the gold answer. It is not a measure of reasoning validity. Judge: qwen/qwen3.5-397b-a17b

| Subset | Screened | Selected | Ambiguous samples | Round-0 disagreements | Useful / misleading / both wrong |
|---|---:|---:|---:|---:|---|
| date_numerical_comparison | 200 | 48 | 10 | 25 | 9 / 13 / 1 |
| bridge_attribute | 200 | 30 | 110 | 17 | 6 / 6 / 1 |
| bridge_person_organization | 200 | 26 | 0 | 14 | 4 / 8 / 1 |
| yes_no_comparison | 200 | 39 | 0 | 14 | 5 / 7 / 0 |
| shared_attribute | 200 | 38 | 10 | 19 | 4 / 12 / 1 |
| multi_constraint_entity | 200 | 19 | 0 | 9 | 1 / 5 / 0 |

date_numerical_comparison screening averages: answer_em=0.635; answer_f1=0.753; support_em=0.549; support_f1=0.800


bridge_attribute screening averages: answer_em=0.571; answer_f1=0.703; support_em=0.258; support_f1=0.647


bridge_person_organization screening averages: answer_em=0.646; answer_f1=0.789; support_em=0.222; support_f1=0.647


yes_no_comparison screening averages: answer_em=0.819; answer_f1=0.819; support_em=0.763; support_f1=0.894


shared_attribute screening averages: answer_em=0.366; answer_f1=0.547; support_em=0.549; support_f1=0.751


multi_constraint_entity screening averages: answer_em=0.601; answer_f1=0.813; support_em=0.279; support_f1=0.693


Review artifacts: `hotpot_item_review.csv`, `events_audit.csv`, `answer_judgments_screen.jsonl`, and `answer_judgments_traj_r0.jsonl`. All judgments and exact generations are saved; caches are keyed by prompts, model, generation settings, and seed.

Unparseable outputs count as incorrect for difficulty screening, as in the ARC pilot. Items with uncertain answer equivalence are withheld from screening selection. Ambiguous independent responses cannot form events. Sentence overlap and citation validity do not establish that the reasoning uses the evidence correctly.

| Condition | Responses | Ambiguous | Invalid | Adoption among valid | Answer F1 | Support F1 |
|---|---:|---:|---:|---:|---:|---:|
| A | 840 | 0 | 9 | 0.442 | 0.753 | 0.756 |
| A_rec | 840 | 0 | 7 | 0.414 | 0.752 | 0.753 |
| A_rx | 840 | 0 | 7 | 0.415 | 0.752 | 0.748 |
| B | 840 | 0 | 14 | 0.599 | 0.679 | 0.736 |
| B_rx | 840 | 0 | 7 | 0.573 | 0.685 | 0.735 |
| C | 840 | 0 | 11 | 0.425 | 0.736 | 0.749 |
| C_rx | 840 | 0 | 2 | 0.408 | 0.749 | 0.752 |
| D | 840 | 0 | 14 | 0.602 | 0.669 | 0.720 |
| D_rx | 840 | 0 | 3 | 0.528 | 0.699 | 0.734 |
| reask_P | 840 | 0 | 11 | 0.235 | 0.704 | 0.735 |
| reask_U | 840 | 0 | 5 | 0.199 | 0.724 | 0.751 |
| reask_rec | 840 | 0 | 2 | 0.204 | 0.720 | 0.749 |
| speakerfree_C_P | 840 | 0 | 7 | 0.631 | 0.656 | 0.724 |
| speakerfree_C_U | 840 | 0 | 4 | 0.651 | 0.653 | 0.726 |
| speakerfree_P | 840 | 0 | 11 | 0.429 | 0.764 | 0.764 |
| speakerfree_U | 840 | 0 | 6 | 0.411 | 0.772 | 0.769 |
| stance_P | 840 | 0 | 14 | 0.476 | 0.673 | 0.704 |
| stance_U | 840 | 0 | 20 | 0.461 | 0.694 | 0.714 |
