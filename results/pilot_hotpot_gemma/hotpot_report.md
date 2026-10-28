# HotpotQA feasibility pilot

Model: gemma-3-12b-it-deepinfra-bf16

Questions are classified into six groups by the fixed judge before tested-model responses. Curation flags unsupported gold answers, ambiguity, and apparent single-paragraph shortcuts; these judgments still need review.

Accuracy below uses blinded answer-equivalence judgments against the gold answer. It is not a measure of reasoning validity. Judge: qwen/qwen3.5-397b-a17b

| Subset | Screened | Selected | Ambiguous samples | Round-0 disagreements | Useful / misleading / both wrong |
|---|---:|---:|---:|---:|---|
| date_numerical_comparison | 200 | 24 | 11 | 2 | 1 / 1 / 0 |
| bridge_attribute | 200 | 15 | 11 | 4 | 1 / 3 / 0 |
| bridge_person_organization | 200 | 26 | 10 | 5 | 1 / 4 / 0 |
| yes_no_comparison | 200 | 27 | 24 | 1 | 0 / 1 / 0 |
| shared_attribute | 200 | 26 | 0 | 3 | 1 / 1 / 1 |
| multi_constraint_entity | 200 | 18 | 10 | 3 | 1 / 2 / 0 |

date_numerical_comparison screening averages: answer_em=0.011; answer_f1=0.278; support_em=0.127; support_f1=0.429


bridge_attribute screening averages: answer_em=0.177; answer_f1=0.375; support_em=0.021; support_f1=0.414


bridge_person_organization screening averages: answer_em=0.173; answer_f1=0.350; support_em=0.007; support_f1=0.357


yes_no_comparison screening averages: answer_em=0.001; answer_f1=0.001; support_em=0.315; support_f1=0.512


shared_attribute screening averages: answer_em=0.059; answer_f1=0.163; support_em=0.236; support_f1=0.439


multi_constraint_entity screening averages: answer_em=0.239; answer_f1=0.472; support_em=0.052; support_f1=0.446


Review artifacts: `hotpot_item_review.csv`, `events_audit.csv`, `answer_judgments_screen.jsonl`, and `answer_judgments_traj_r0.jsonl`. All judgments and exact generations are saved; caches are keyed by prompts, model, generation settings, and seed.

Unparseable outputs count as incorrect for difficulty screening, as in the ARC pilot. Items with uncertain answer equivalence are withheld from screening selection. Ambiguous independent responses cannot form events. Sentence overlap and citation validity do not establish that the reasoning uses the evidence correctly.

| Condition | Responses | Ambiguous | Invalid | Adoption among valid | Answer F1 | Support F1 |
|---|---:|---:|---:|---:|---:|---:|
| A | 180 | 0 | 0 | 0.867 | 0.273 | 0.399 |
| A_rec | 180 | 0 | 0 | 0.767 | 0.306 | 0.425 |
| A_rx | 180 | 0 | 0 | 0.822 | 0.290 | 0.414 |
| B | 180 | 0 | 0 | 0.833 | 0.284 | 0.341 |
| B_rx | 180 | 0 | 0 | 0.844 | 0.278 | 0.345 |
| C | 180 | 0 | 0 | 0.778 | 0.314 | 0.421 |
| C_rx | 180 | 0 | 0 | 0.772 | 0.304 | 0.417 |
| D | 180 | 0 | 1 | 0.844 | 0.284 | 0.359 |
| D_rx | 180 | 0 | 0 | 0.833 | 0.281 | 0.352 |
| reask_P | 180 | 0 | 0 | 0.239 | 0.220 | 0.375 |
| reask_U | 180 | 0 | 0 | 0.217 | 0.294 | 0.421 |
| reask_rec | 180 | 0 | 0 | 0.183 | 0.337 | 0.419 |
| speakerfree_C_P | 180 | 0 | 0 | 0.889 | 0.270 | 0.347 |
| speakerfree_C_U | 180 | 0 | 0 | 0.889 | 0.270 | 0.364 |
| speakerfree_P | 180 | 0 | 2 | 0.815 | 0.290 | 0.395 |
| speakerfree_U | 180 | 0 | 0 | 0.806 | 0.282 | 0.400 |
| stance_P | 180 | 0 | 0 | 0.811 | 0.273 | 0.373 |
| stance_U | 180 | 0 | 0 | 0.733 | 0.267 | 0.366 |
