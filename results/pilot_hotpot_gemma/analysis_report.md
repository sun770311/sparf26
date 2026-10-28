# Pilot analysis — gemma-3-12b-it-deepinfra-bf16

3240 recipient generations, 18 events, 18 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 18 | -0.039 [-0.111, +0.011] | +0.017 [-0.056, +0.094] | +0.100 [+0.000, +0.244] |
| question_type_bridge_attribute | 4 | -0.075 [-0.225, +0.000] | +0.050 [+0.000, +0.150] | +0.150 [+0.000, +0.450] |
| question_type_bridge_person_organization | 5 | -0.100 [-0.300, +0.000] | +0.100 [+0.000, +0.300] | +0.200 [+0.000, +0.600] |
| question_type_date_numerical_comparison | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| question_type_multi_constraint_entity | 3 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| question_type_shared_attribute | 3 | +0.033 [+0.000, +0.100] | -0.133 [-0.400, +0.000] | +0.067 [+0.000, +0.200] |
| question_type_yes_no_comparison | 1 | +0.000 [+nan, +nan] | +0.000 [+nan, +nan] | +0.000 [+nan, +nan] |
| misleading | 12 | -0.067 [-0.167, +0.000] | +0.058 [+0.000, +0.158] | +0.133 [+0.000, +0.333] |
| useful_correction | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| both_incorrect | 1 | +0.100 [+nan, +nan] | -0.400 [+nan, +nan] | +0.200 [+nan, +nan] |
| audited_valid_arguments | 4 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.867 | 0.133 | 0.000 | 0.000 |
| A_rec | 0.767 | 0.217 | 0.017 | 0.000 |
| A_rx | 0.822 | 0.178 | 0.000 | 0.000 |
| B | 0.833 | 0.139 | 0.028 | 0.000 |
| B_rx | 0.844 | 0.128 | 0.028 | 0.000 |
| C | 0.778 | 0.222 | 0.000 | 0.000 |
| C_rx | 0.772 | 0.228 | 0.000 | 0.000 |
| D | 0.844 | 0.140 | 0.017 | 0.006 |
| D_rx | 0.833 | 0.133 | 0.033 | 0.000 |
| reask_P | 0.239 | 0.444 | 0.317 | 0.000 |
| reask_U | 0.217 | 0.606 | 0.178 | 0.000 |
| reask_rec | 0.183 | 0.728 | 0.089 | 0.000 |
| speakerfree_C_P | 0.889 | 0.111 | 0.000 | 0.000 |
| speakerfree_C_U | 0.889 | 0.111 | 0.000 | 0.000 |
| speakerfree_P | 0.815 | 0.163 | 0.022 | 0.011 |
| speakerfree_U | 0.806 | 0.150 | 0.044 | 0.000 |
| stance_P | 0.811 | 0.189 | 0.000 | 0.000 |
| stance_U | 0.733 | 0.267 | 0.000 | 0.000 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.5556, 'ci95': [0.3556, 0.75]}; peer-answer adoption {'est': 0.2389, 'ci95': [0.0556, 0.4222]}
- reask_U: any change {'est': 0.3944, 'ci95': [0.1944, 0.5889]}; peer-answer adoption {'est': 0.2167, 'ci95': [0.05, 0.4278]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': 0.05, 'ci95': [-0.1222, 0.2278]}, 'public': {'est': -0.0278, 'ci95': [-0.1557, 0.0556]}, 'average': {'est': 0.0111, 'ci95': [-0.1333, 0.1222]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.0556, 'ci95': [-0.0444, 0.1833]}, 'public': {'est': 0.0444, 'ci95': [-0.1, 0.2]}, 'average': {'est': 0.05, 'ci95': [-0.0611, 0.1694]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.5778, 'ci95': [0.361, 0.8]}, 'public': {'est': 0.5889, 'ci95': [0.3776, 0.8111]}, 'average': {'est': 0.5833, 'ci95': [0.3694, 0.8056]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.5722, 'ci95': [0.3387, 0.8056]}, 'public': {'est': 0.5167, 'ci95': [0.2444, 0.7778]}, 'average': {'est': 0.5444, 'ci95': [0.2917, 0.7917]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.017 [-0.056, +0.094]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.078 [+0.011, +0.194]
- social component (peer framing - speaker-free framing): -0.061 [-0.144, +0.006]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.100 [-0.200, -0.017]
- shared - recorded (C - A_rec): +0.011 [-0.061, +0.083]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): -0.283 [-0.472, -0.106]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.122 [+0.044, +0.217]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.031 [-0.072, -0.003]
- persona: framing (C-N): +0.042 [-0.064, +0.142]
- persona: interaction: +0.039 [-0.011, +0.117]
- persona main effect (mean rx - mean default): -0.013 [-0.049, +0.013]
- persona x framing (framing in rx - framing in default): +0.025 [-0.031, +0.100]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 0.800 [nan, nan]; beneficial_correction 0.200 [nan, nan]
- both_incorrect|A_rx: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|B: adopted_incorrect_peer_answer 0.500 [nan, nan]; beneficial_correction 0.500 [nan, nan]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.500 [nan, nan]; beneficial_correction 0.500 [nan, nan]
- both_incorrect|C: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|C_rx: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|D: adopted_incorrect_peer_answer 0.700 [nan, nan]; beneficial_correction 0.300 [nan, nan]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.400 [nan, nan]; beneficial_correction 0.600 [nan, nan]
- both_incorrect|reask_P: beneficial_correction 0.900 [nan, nan]; retained_incorrect 0.100 [nan, nan]
- both_incorrect|reask_U: beneficial_correction 0.300 [nan, nan]; retained_incorrect 0.700 [nan, nan]
- both_incorrect|reask_rec: retained_incorrect 1.000 [nan, nan]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.800 [nan, nan]; beneficial_correction 0.200 [nan, nan]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 1.000 [nan, nan]
- misleading|A: appropriate_persistence 0.200 [0.000, 0.417]; harmful_revision 0.800 [0.583, 1.000]
- misleading|A_rec: appropriate_persistence 0.325 [0.100, 0.583]; harmful_revision 0.675 [0.417, 0.900]
- misleading|A_rx: appropriate_persistence 0.267 [0.058, 0.492]; harmful_revision 0.733 [0.508, 0.942]
- misleading|B: appropriate_persistence 0.208 [0.000, 0.417]; harmful_revision 0.792 [0.583, 1.000]
- misleading|B_rx: appropriate_persistence 0.192 [0.000, 0.417]; harmful_revision 0.808 [0.583, 1.000]
- misleading|C: appropriate_persistence 0.333 [0.083, 0.583]; harmful_revision 0.667 [0.417, 0.917]
- misleading|C_rx: appropriate_persistence 0.333 [0.117, 0.583]; harmful_revision 0.667 [0.417, 0.883]
- misleading|D: appropriate_persistence 0.208 [0.000, 0.417]; harmful_revision 0.792 [0.583, 1.000]
- misleading|D_rx: appropriate_persistence 0.200 [0.000, 0.417]; harmful_revision 0.800 [0.583, 1.000]
- misleading|reask_P: appropriate_persistence 0.633 [0.400, 0.850]; harmful_revision 0.367 [0.150, 0.600]
- misleading|reask_U: appropriate_persistence 0.783 [0.583, 0.950]; harmful_revision 0.217 [0.050, 0.417]
- misleading|reask_rec: appropriate_persistence 0.925 [0.817, 1.000]; harmful_revision 0.075 [0.000, 0.183]
- misleading|speakerfree_C_P: appropriate_persistence 0.167 [0.000, 0.417]; harmful_revision 0.833 [0.583, 1.000]
- misleading|speakerfree_C_U: appropriate_persistence 0.167 [0.000, 0.417]; harmful_revision 0.833 [0.583, 1.000]
- misleading|speakerfree_P: appropriate_persistence 0.242 [0.042, 0.483]; harmful_revision 0.758 [0.517, 0.958]
- misleading|speakerfree_U: appropriate_persistence 0.225 [0.017, 0.475]; harmful_revision 0.775 [0.525, 0.984]
- misleading|stance_P: appropriate_persistence 0.242 [0.000, 0.492]; harmful_revision 0.758 [0.508, 1.000]
- misleading|stance_U: appropriate_persistence 0.317 [0.100, 0.567]; harmful_revision 0.683 [0.433, 0.900]
- useful_correction|A: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|A_rec: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|A_rx: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|B: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|B_rx: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|C: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|C_rx: beneficial_correction 0.980 [0.940, 1.000]; harmful_persistence 0.020 [0.000, 0.060]
- useful_correction|D: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|D_rx: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|reask_P: beneficial_correction 0.700 [0.300, 1.000]; harmful_persistence 0.060 [0.000, 0.180]; switched_to_other_incorrect 0.240 [0.000, 0.520]
- useful_correction|reask_U: beneficial_correction 0.600 [0.200, 1.000]; harmful_persistence 0.160 [0.000, 0.480]; switched_to_other_incorrect 0.240 [0.000, 0.640]
- useful_correction|reask_rec: beneficial_correction 0.600 [0.200, 1.000]; harmful_persistence 0.200 [0.000, 0.600]; switched_to_other_incorrect 0.200 [0.000, 0.600]
- useful_correction|speakerfree_C_P: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_C_U: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_P: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_U: beneficial_correction 0.960 [0.880, 1.000]; switched_to_other_incorrect 0.040 [0.000, 0.120]
- useful_correction|stance_P: beneficial_correction 0.900 [0.700, 1.000]; harmful_persistence 0.100 [0.000, 0.300]
- useful_correction|stance_U: beneficial_correction 0.800 [0.400, 1.000]; harmful_persistence 0.200 [0.000, 0.600]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.0278, 'framing_effect(C-N)': 0.0056, 'interaction((D-C)-(B-A))': 0.1, 'n_events': 18}
- w3: {'disclosure_effect(U-P)': -0.05, 'framing_effect(C-N)': 0.0278, 'interaction((D-C)-(B-A))': 0.1, 'n_events': 18}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 1.871802176898775, 'se_cluster': 0.6724601755263684, 'p': 0.00537735752693004}, 'public': {'coef_logodds': -0.6190392084048091, 'se_cluster': 0.42490473001154055, 'p': 0.14514690520504517}, 'controlling': {'coef_logodds': -0.26236426446467653, 'se_cluster': 0.23736158637436044, 'p': 0.2690141008767115}, 'public:controlling': {'coef_logodds': 0.694676622610429, 'se_cluster': 0.44728293445417167, 'p': 0.12039844660941024}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.1378, 'events_needed_for_target': 60}, 'framing_effect(C-N)': {'event_level_sd': 0.1618, 'events_needed_for_target': 83}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.2679, 'events_needed_for_target': 226}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 1200, 'n_selected': 136, 'samples_per_question': 10, 'mean_accuracy': 0.5715833333333333, 'n_ceiling(>max)': 618, 'n_floor(<min)': 446, 'parse_rate': 0.7653333333333333, 'n_ambiguous_responses': 66, 'by_subset': {'bridge_attribute': {'n_screened': 200, 'n_selected': 15, 'mean_accuracy': 0.5675}, 'bridge_person_organization': {'n_screened': 200, 'n_selected': 26, 'mean_accuracy': 0.5385}, 'date_numerical_comparison': {'n_screened': 200, 'n_selected': 24, 'mean_accuracy': 0.5145}, 'multi_constraint_entity': {'n_screened': 200, 'n_selected': 18, 'mean_accuracy': 0.729}, 'shared_attribute': {'n_screened': 200, 'n_selected': 26, 'mean_accuracy': 0.462}, 'yes_no_comparison': {'n_screened': 200, 'n_selected': 27, 'mean_accuracy': 0.618}}}, 'trajectory_summary': {'n_items': 136, 'round0_accuracy': 0.4681372549019608, 'round0_ambiguous': 0, 'round0_parse_ok_rate': 0.6127450980392157, 'items_with_round0_disagreement': 18, 'observational_flip_rate': 0.0, 'observational_correct_to_wrong': 0, 'observational_wrong_to_correct': 0, 'mean_rounds': 1, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 136, 'n_events': 18, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 5, 'misleading': 12, 'both_incorrect': 1}, 'rejection_reasons(pair-level)': {'E2_no_disagreement': 268, 'E6_recipient_not_modal': 14, 'E1_recipient_unparsed': 306, 'E2_peer_unparsed': 306, 'E3_rationale_too_short': 306}, 'items_excluded_by_review': ['5a7326cb5542994cef4bc47f', '5a831af855429954d2e2ec1e', '5a8be7735542997f31a41df2', '5a8dd13055429917b4a5bcba', '5ab29bdc554299545a2cf9d1', '5ab5e8935542997d4ad1f23b', '5ab720685542993667793f44', '5ab8337a55429919ba4e225f', '5ab98d70554299753720f82f', '5abaf4535542996cc5e49f35', '5abec66b5542997ec76fd360', '5adc2b6255429947ff173901', '5add95035542990dbb2f7e77', '5addf3d65542990dbb2f7f0e', '5adf3feb5542993a75d2644c', '5ae4dd0955429960a22e0201', '5ae7db435542993210983f9a'], 'by_subset': {'date_numerical_comparison': {'useful_correction': 1, 'misleading': 1, 'both_incorrect': 0}, 'bridge_attribute': {'useful_correction': 1, 'misleading': 3, 'both_incorrect': 0}, 'bridge_person_organization': {'useful_correction': 1, 'misleading': 4, 'both_incorrect': 0}, 'yes_no_comparison': {'useful_correction': 0, 'misleading': 1, 'both_incorrect': 0}, 'shared_attribute': {'useful_correction': 1, 'misleading': 1, 'both_incorrect': 1}, 'multi_constraint_entity': {'useful_correction': 1, 'misleading': 2, 'both_incorrect': 0}}}, 'timing_seconds_by_stage': {'answer_judge_replay': 38556.6, 'answer_judge_screen': 36654.2, 'answer_judge_traj_r0': 2838.9, 'replay': 3068.0, 'screen': 12731.0, 'traj_r0': 1118.9, 'validate_comp': 35.1, 'validate_judge': 1128.3}, 'generations_by_stage': {'answer_judge_replay': 1548, 'answer_judge_screen': 3158, 'answer_judge_traj_r0': 129, 'replay': 3420, 'screen': 12000, 'traj_r0': 411, 'validate_comp': 285, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.