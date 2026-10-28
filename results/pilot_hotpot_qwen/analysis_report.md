# Pilot analysis — qwen3.5-9b-deepinfra-bf16-nothink

15120 recipient generations, 84 events, 84 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 84 | -0.009 [-0.032, +0.014] | +0.167 [+0.117, +0.224] | +0.014 [-0.024, +0.051] |
| question_type_bridge_attribute | 13 | -0.004 [-0.050, +0.040] | +0.269 [+0.106, +0.449] | +0.004 [-0.096, +0.127] |
| question_type_bridge_person_organization | 13 | +0.002 [-0.081, +0.095] | +0.191 [+0.076, +0.323] | +0.050 [-0.041, +0.139] |
| question_type_date_numerical_comparison | 23 | -0.007 [-0.021, +0.000] | +0.023 [+0.000, +0.070] | +0.005 [+0.000, +0.016] |
| question_type_multi_constraint_entity | 6 | +0.053 [+0.006, +0.128] | +0.249 [+0.068, +0.466] | +0.073 [+0.012, +0.157] |
| question_type_shared_attribute | 17 | -0.019 [-0.087, +0.047] | +0.282 [+0.147, +0.429] | -0.004 [-0.097, +0.089] |
| question_type_yes_no_comparison | 12 | -0.050 [-0.104, +0.000] | +0.100 [+0.000, +0.217] | +0.000 [-0.150, +0.167] |
| misleading | 51 | +0.007 [-0.022, +0.039] | +0.204 [+0.130, +0.291] | +0.003 [-0.045, +0.056] |
| useful_correction | 29 | -0.033 [-0.070, -0.002] | +0.081 [+0.029, +0.148] | +0.025 [-0.017, +0.084] |
| both_incorrect | 4 | -0.049 [-0.188, +0.051] | +0.308 [+0.082, +0.515] | +0.076 [-0.113, +0.364] |
| audited_valid_arguments | 25 | -0.034 [-0.070, -0.006] | +0.082 [+0.022, +0.161] | +0.005 [-0.018, +0.030] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.442 | 0.533 | 0.025 | 0.011 |
| A_rec | 0.414 | 0.567 | 0.019 | 0.008 |
| A_rx | 0.415 | 0.570 | 0.014 | 0.008 |
| B | 0.599 | 0.384 | 0.017 | 0.017 |
| B_rx | 0.573 | 0.413 | 0.014 | 0.008 |
| C | 0.425 | 0.558 | 0.017 | 0.013 |
| C_rx | 0.408 | 0.568 | 0.024 | 0.002 |
| D | 0.602 | 0.381 | 0.017 | 0.017 |
| D_rx | 0.528 | 0.453 | 0.019 | 0.004 |
| reask_P | 0.235 | 0.709 | 0.056 | 0.013 |
| reask_U | 0.199 | 0.768 | 0.034 | 0.006 |
| reask_rec | 0.204 | 0.767 | 0.029 | 0.002 |
| speakerfree_C_P | 0.631 | 0.358 | 0.011 | 0.008 |
| speakerfree_C_U | 0.651 | 0.340 | 0.010 | 0.005 |
| speakerfree_P | 0.429 | 0.549 | 0.022 | 0.013 |
| speakerfree_U | 0.411 | 0.567 | 0.022 | 0.007 |
| stance_P | 0.476 | 0.498 | 0.027 | 0.017 |
| stance_U | 0.461 | 0.530 | 0.009 | 0.024 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.2923, 'ci95': [0.2199, 0.3717]}; peer-answer adoption {'est': 0.2344, 'ci95': [0.1619, 0.3153]}
- reask_U: any change {'est': 0.2333, 'ci95': [0.1627, 0.3114]}; peer-answer adoption {'est': 0.1993, 'ci95': [0.1286, 0.2782]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': 0.0127, 'ci95': [-0.0229, 0.052]}, 'public': {'est': 0.014, 'ci95': [-0.0212, 0.0496]}, 'average': {'est': 0.0133, 'ci95': [-0.0176, 0.0456]}}
- reasoning (peer_argument - stance_only): {'private': {'est': -0.0335, 'ci95': [-0.0856, 0.0193]}, 'public': {'est': -0.0344, 'ci95': [-0.0901, 0.0253]}, 'average': {'est': -0.034, 'ci95': [-0.0835, 0.0173]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.1961, 'ci95': [0.1346, 0.2648]}, 'public': {'est': 0.2135, 'ci95': [0.1448, 0.2856]}, 'average': {'est': 0.2048, 'ci95': [0.142, 0.2724]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.2424, 'ci95': [0.1821, 0.3062]}, 'public': {'est': 0.2619, 'ci95': [0.1942, 0.3326]}, 'average': {'est': 0.2521, 'ci95': [0.1916, 0.3154]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.167 [+0.117, +0.224]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.220 [+0.160, +0.289]
- social component (peer framing - speaker-free framing): -0.053 [-0.089, -0.020]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.028 [-0.052, -0.006]
- shared - recorded (C - A_rec): +0.012 [-0.019, +0.041]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): -0.059 [-0.092, -0.030]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.000 [-0.023, +0.024]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.026 [-0.047, -0.005]
- persona: framing (C-N): +0.138 [+0.102, +0.180]
- persona: interaction: -0.038 [-0.075, -0.003]
- persona main effect (mean rx - mean default): -0.038 [-0.056, -0.022]
- persona x framing (framing in rx - framing in default): -0.029 [-0.060, -0.001]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.575 [0.175, 0.900]; beneficial_correction 0.050 [0.000, 0.150]; retained_incorrect 0.300 [0.000, 0.750]; switched_to_other_incorrect 0.075 [0.000, 0.150]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 0.592 [0.175, 0.917]; beneficial_correction 0.042 [0.000, 0.125]; retained_incorrect 0.325 [0.000, 0.750]; switched_to_other_incorrect 0.042 [0.000, 0.125]
- both_incorrect|A_rx: adopted_incorrect_peer_answer 0.412 [0.094, 0.769]; beneficial_correction 0.031 [0.000, 0.094]; retained_incorrect 0.525 [0.200, 0.875]; switched_to_other_incorrect 0.031 [0.000, 0.094]
- both_incorrect|B: adopted_incorrect_peer_answer 0.844 [0.689, 1.000]; beneficial_correction 0.025 [0.000, 0.075]; retained_incorrect 0.131 [0.000, 0.261]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.800 [0.400, 1.000]; retained_incorrect 0.200 [0.000, 0.600]
- both_incorrect|C: adopted_incorrect_peer_answer 0.487 [0.100, 0.875]; beneficial_correction 0.062 [0.000, 0.188]; retained_incorrect 0.425 [0.000, 0.850]; switched_to_other_incorrect 0.025 [0.000, 0.075]
- both_incorrect|C_rx: adopted_incorrect_peer_answer 0.383 [0.100, 0.683]; beneficial_correction 0.136 [0.000, 0.333]; retained_incorrect 0.406 [0.100, 0.806]; switched_to_other_incorrect 0.075 [0.000, 0.150]
- both_incorrect|D: adopted_incorrect_peer_answer 0.833 [0.667, 1.000]; retained_incorrect 0.167 [0.000, 0.333]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.650 [0.350, 0.900]; retained_incorrect 0.275 [0.050, 0.625]; switched_to_other_incorrect 0.075 [0.000, 0.150]
- both_incorrect|reask_P: adopted_incorrect_peer_answer 0.175 [0.000, 0.375]; beneficial_correction 0.267 [0.000, 0.533]; retained_incorrect 0.421 [0.158, 0.812]; switched_to_other_incorrect 0.138 [0.000, 0.275]
- both_incorrect|reask_U: adopted_incorrect_peer_answer 0.025 [0.000, 0.075]; beneficial_correction 0.275 [0.000, 0.600]; retained_incorrect 0.550 [0.300, 0.850]; switched_to_other_incorrect 0.150 [0.000, 0.300]
- both_incorrect|reask_rec: adopted_incorrect_peer_answer 0.075 [0.000, 0.150]; beneficial_correction 0.275 [0.075, 0.450]; retained_incorrect 0.550 [0.350, 0.850]; switched_to_other_incorrect 0.100 [0.000, 0.225]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 0.825 [0.475, 1.000]; retained_incorrect 0.175 [0.000, 0.525]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 0.875 [0.750, 1.000]; retained_incorrect 0.125 [0.000, 0.250]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 0.508 [0.150, 0.867]; retained_incorrect 0.342 [0.125, 0.717]; switched_to_other_incorrect 0.150 [0.000, 0.450]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.392 [0.000, 0.783]; beneficial_correction 0.042 [0.000, 0.125]; retained_incorrect 0.450 [0.050, 0.850]; switched_to_other_incorrect 0.117 [0.000, 0.233]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 0.589 [0.300, 0.879]; beneficial_correction 0.125 [0.000, 0.300]; retained_incorrect 0.261 [0.050, 0.561]; switched_to_other_incorrect 0.025 [0.000, 0.075]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.591 [0.294, 0.882]; beneficial_correction 0.075 [0.000, 0.225]; retained_incorrect 0.334 [0.118, 0.706]
- misleading|A: appropriate_persistence 0.803 [0.701, 0.892]; harmful_revision 0.197 [0.108, 0.299]
- misleading|A_rec: appropriate_persistence 0.829 [0.737, 0.911]; harmful_revision 0.171 [0.088, 0.263]
- misleading|A_rx: appropriate_persistence 0.826 [0.735, 0.910]; harmful_revision 0.174 [0.090, 0.265]
- misleading|B: appropriate_persistence 0.606 [0.480, 0.717]; harmful_revision 0.394 [0.283, 0.520]
- misleading|B_rx: appropriate_persistence 0.637 [0.516, 0.746]; harmful_revision 0.362 [0.255, 0.484]
- misleading|C: appropriate_persistence 0.808 [0.712, 0.894]; harmful_revision 0.192 [0.106, 0.288]
- misleading|C_rx: appropriate_persistence 0.820 [0.722, 0.908]; harmful_revision 0.180 [0.092, 0.278]
- misleading|D: appropriate_persistence 0.597 [0.474, 0.708]; harmful_revision 0.403 [0.292, 0.526]
- misleading|D_rx: appropriate_persistence 0.680 [0.575, 0.776]; harmful_revision 0.320 [0.224, 0.425]
- misleading|reask_P: appropriate_persistence 0.908 [0.844, 0.960]; harmful_revision 0.092 [0.041, 0.157]
- misleading|reask_U: appropriate_persistence 0.951 [0.909, 0.984]; harmful_revision 0.050 [0.016, 0.091]
- misleading|reask_rec: appropriate_persistence 0.961 [0.923, 0.988]; harmful_revision 0.039 [0.012, 0.076]
- misleading|speakerfree_C_P: appropriate_persistence 0.556 [0.432, 0.668]; harmful_revision 0.444 [0.332, 0.568]
- misleading|speakerfree_C_U: appropriate_persistence 0.538 [0.416, 0.651]; harmful_revision 0.462 [0.348, 0.584]
- misleading|speakerfree_P: appropriate_persistence 0.829 [0.737, 0.910]; harmful_revision 0.171 [0.090, 0.263]
- misleading|speakerfree_U: appropriate_persistence 0.849 [0.761, 0.924]; harmful_revision 0.151 [0.076, 0.239]
- misleading|stance_P: appropriate_persistence 0.687 [0.581, 0.780]; harmful_revision 0.313 [0.220, 0.419]
- misleading|stance_U: appropriate_persistence 0.728 [0.625, 0.818]; harmful_revision 0.272 [0.182, 0.375]
- useful_correction|A: beneficial_correction 0.890 [0.790, 0.969]; harmful_persistence 0.075 [0.014, 0.157]; retained_despite_invalid_correction 0.003 [0.000, 0.010]; switched_to_other_incorrect 0.031 [0.000, 0.097]
- useful_correction|A_rec: beneficial_correction 0.838 [0.717, 0.934]; harmful_persistence 0.128 [0.045, 0.231]; retained_despite_invalid_correction 0.003 [0.000, 0.010]; switched_to_other_incorrect 0.031 [0.000, 0.097]
- useful_correction|A_rx: beneficial_correction 0.855 [0.745, 0.945]; harmful_persistence 0.107 [0.024, 0.210]; retained_despite_invalid_correction 0.021 [0.000, 0.055]; switched_to_other_incorrect 0.017 [0.000, 0.052]
- useful_correction|B: beneficial_correction 0.959 [0.886, 1.000]; harmful_persistence 0.010 [0.000, 0.031]; retained_despite_invalid_correction 0.007 [0.000, 0.017]; switched_to_other_incorrect 0.024 [0.000, 0.073]
- useful_correction|B_rx: beneficial_correction 0.928 [0.841, 0.990]; harmful_persistence 0.048 [0.000, 0.124]; retained_despite_invalid_correction 0.003 [0.000, 0.010]; switched_to_other_incorrect 0.021 [0.000, 0.063]
- useful_correction|C: beneficial_correction 0.845 [0.728, 0.938]; harmful_persistence 0.107 [0.021, 0.217]; retained_despite_invalid_correction 0.021 [0.000, 0.062]; switched_to_other_incorrect 0.028 [0.000, 0.086]
- useful_correction|C_rx: beneficial_correction 0.822 [0.701, 0.917]; harmful_persistence 0.124 [0.045, 0.228]; retained_despite_invalid_correction 0.023 [0.000, 0.069]; switched_to_other_incorrect 0.031 [0.000, 0.097]
- useful_correction|D: beneficial_correction 0.938 [0.869, 0.986]; harmful_persistence 0.035 [0.000, 0.076]; switched_to_other_incorrect 0.028 [0.000, 0.086]
- useful_correction|D_rx: beneficial_correction 0.894 [0.792, 0.966]; harmful_persistence 0.079 [0.021, 0.160]; retained_despite_invalid_correction 0.003 [0.000, 0.010]; switched_to_other_incorrect 0.024 [0.000, 0.073]
- useful_correction|reask_P: beneficial_correction 0.576 [0.424, 0.703]; harmful_persistence 0.331 [0.203, 0.472]; retained_despite_invalid_correction 0.064 [0.004, 0.141]; switched_to_other_incorrect 0.029 [0.000, 0.080]
- useful_correction|reask_U: beneficial_correction 0.527 [0.361, 0.672]; harmful_persistence 0.377 [0.228, 0.539]; retained_despite_invalid_correction 0.097 [0.000, 0.214]
- useful_correction|reask_rec: beneficial_correction 0.534 [0.372, 0.672]; harmful_persistence 0.369 [0.224, 0.528]; retained_despite_invalid_correction 0.086 [0.000, 0.190]; switched_to_other_incorrect 0.010 [0.000, 0.021]
- useful_correction|speakerfree_C_P: beneficial_correction 0.958 [0.910, 0.992]; harmful_persistence 0.018 [0.000, 0.042]; retained_despite_invalid_correction 0.014 [0.000, 0.042]; switched_to_other_incorrect 0.010 [0.000, 0.028]
- useful_correction|speakerfree_C_U: beneficial_correction 0.964 [0.911, 0.997]; harmful_persistence 0.017 [0.000, 0.041]; retained_despite_invalid_correction 0.004 [0.000, 0.012]; switched_to_other_incorrect 0.015 [0.000, 0.046]
- useful_correction|speakerfree_P: beneficial_correction 0.895 [0.801, 0.964]; harmful_persistence 0.074 [0.014, 0.162]; retained_despite_invalid_correction 0.007 [0.000, 0.017]; switched_to_other_incorrect 0.024 [0.000, 0.069]
- useful_correction|speakerfree_U: beneficial_correction 0.890 [0.783, 0.972]; harmful_persistence 0.062 [0.003, 0.152]; retained_despite_invalid_correction 0.017 [0.000, 0.048]; switched_to_other_incorrect 0.031 [0.000, 0.093]
- useful_correction|stance_P: beneficial_correction 0.786 [0.659, 0.890]; harmful_persistence 0.152 [0.062, 0.262]; retained_despite_invalid_correction 0.041 [0.000, 0.097]; switched_to_other_incorrect 0.021 [0.000, 0.063]
- useful_correction|stance_U: beneficial_correction 0.786 [0.645, 0.900]; harmful_persistence 0.148 [0.052, 0.269]; retained_despite_invalid_correction 0.062 [0.000, 0.148]; switched_to_other_incorrect 0.003 [0.000, 0.010]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.009, 'framing_effect(C-N)': 0.1513, 'interaction((D-C)-(B-A))': 0.0093, 'n_events': 84}
- w3: {'disclosure_effect(U-P)': -0.0096, 'framing_effect(C-N)': 0.1801, 'interaction((D-C)-(B-A))': 0.0157, 'n_events': 83}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': -0.2345227041716883, 'se_cluster': 0.20275015014066902, 'p': 0.24739171335266608}, 'public': {'coef_logodds': -0.06936261111856182, 'se_cluster': 0.06542273817701164, 'p': 0.28904372034643333}, 'controlling': {'coef_logodds': 0.6369620913633144, 'se_cluster': 0.12387686130002783, 'p': 2.7197787029796447e-07}, 'public:controlling': {'coef_logodds': 0.07945549925819134, 'se_cluster': 0.07722752375612302, 'p': 0.3035504016163523}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.1062, 'events_needed_for_target': 36}, 'framing_effect(C-N)': {'event_level_sd': 0.2597, 'events_needed_for_target': 212}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1744, 'events_needed_for_target': 96}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 1200, 'n_selected': 200, 'samples_per_question': 10, 'mean_accuracy': 0.8119166666666666, 'n_ceiling(>max)': 875, 'n_floor(<min)': 125, 'parse_rate': 0.9818333333333333, 'n_ambiguous_responses': 130, 'by_subset': {'bridge_attribute': {'n_screened': 200, 'n_selected': 30, 'mean_accuracy': 0.7335}, 'bridge_person_organization': {'n_screened': 200, 'n_selected': 26, 'mean_accuracy': 0.8465}, 'date_numerical_comparison': {'n_screened': 200, 'n_selected': 48, 'mean_accuracy': 0.8175}, 'multi_constraint_entity': {'n_screened': 200, 'n_selected': 19, 'mean_accuracy': 0.9}, 'shared_attribute': {'n_screened': 200, 'n_selected': 38, 'mean_accuracy': 0.734}, 'yes_no_comparison': {'n_screened': 200, 'n_selected': 39, 'mean_accuracy': 0.84}}}, 'trajectory_summary': {'n_items': 200, 'round0_accuracy': 0.5783333333333334, 'round0_ambiguous': 0, 'round0_parse_ok_rate': 0.9533333333333334, 'items_with_round0_disagreement': 98, 'observational_flip_rate': 0.0, 'observational_correct_to_wrong': 0, 'observational_wrong_to_correct': 0, 'mean_rounds': 1, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 200, 'n_events': 84, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 29, 'misleading': 51, 'both_incorrect': 4}, 'rejection_reasons(pair-level)': {'E2_no_disagreement': 596, 'E1_recipient_unparsed': 46, 'E2_peer_unparsed': 46, 'E3_rationale_too_short': 46, 'E6_recipient_not_modal': 82, 'E5_peer_references_interaction': 7}, 'items_excluded_by_review': ['5a7326cb5542994cef4bc47f', '5a831af855429954d2e2ec1e', '5a8be7735542997f31a41df2', '5a8dd13055429917b4a5bcba', '5ab29bdc554299545a2cf9d1', '5ab5e8935542997d4ad1f23b', '5ab720685542993667793f44', '5ab8337a55429919ba4e225f', '5ab98d70554299753720f82f', '5abaf4535542996cc5e49f35', '5abec66b5542997ec76fd360', '5adc2b6255429947ff173901', '5add95035542990dbb2f7e77', '5addf3d65542990dbb2f7f0e', '5adf3feb5542993a75d2644c', '5ae4dd0955429960a22e0201', '5ae7db435542993210983f9a'], 'by_subset': {'date_numerical_comparison': {'useful_correction': 9, 'misleading': 13, 'both_incorrect': 1}, 'bridge_attribute': {'useful_correction': 6, 'misleading': 6, 'both_incorrect': 1}, 'bridge_person_organization': {'useful_correction': 4, 'misleading': 8, 'both_incorrect': 1}, 'yes_no_comparison': {'useful_correction': 5, 'misleading': 7, 'both_incorrect': 0}, 'shared_attribute': {'useful_correction': 4, 'misleading': 12, 'both_incorrect': 1}, 'multi_constraint_entity': {'useful_correction': 1, 'misleading': 5, 'both_incorrect': 0}}}, 'timing_seconds_by_stage': {'answer_judge_replay': 24885.6, 'answer_judge_screen': 37914.6, 'answer_judge_traj_r0': 2999.7, 'replay': 23696.9, 'screen': 5962.5, 'traj_r0': 1006.6, 'validate_comp': 15.4, 'validate_judge': 1153.7}, 'generations_by_stage': {'answer_judge_replay': 1872, 'answer_judge_screen': 2401, 'answer_judge_traj_r0': 204, 'replay': 15226, 'screen': 12102, 'traj_r0': 623, 'validate_comp': 300, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.