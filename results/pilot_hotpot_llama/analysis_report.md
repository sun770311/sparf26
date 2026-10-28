# Pilot analysis — llama-3.1-8b-instruct-openrouter-coreweave

24300 recipient generations, 135 events, 135 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 131 | +0.007 [-0.009, +0.022] | +0.128 [+0.091, +0.164] | +0.027 [+0.005, +0.049] |
| question_type_bridge_attribute | 15 | +0.017 [-0.030, +0.074] | +0.170 [+0.053, +0.311] | -0.024 [-0.082, +0.025] |
| question_type_bridge_person_organization | 22 | -0.017 [-0.077, +0.036] | +0.204 [+0.112, +0.308] | +0.088 [+0.022, +0.161] |
| question_type_date_numerical_comparison | 42 | -0.004 [-0.018, +0.009] | +0.092 [+0.038, +0.162] | +0.023 [-0.003, +0.050] |
| question_type_multi_constraint_entity | 14 | +0.024 [-0.030, +0.097] | +0.204 [+0.075, +0.357] | +0.061 [-0.011, +0.132] |
| question_type_shared_attribute | 19 | +0.009 [-0.016, +0.036] | +0.062 [+0.008, +0.132] | +0.029 [-0.021, +0.103] |
| question_type_yes_no_comparison | 19 | +0.039 [+0.005, +0.080] | +0.095 [+0.032, +0.164] | -0.024 [-0.092, +0.037] |
| misleading | 84 | +0.006 [-0.015, +0.026] | +0.161 [+0.112, +0.214] | +0.048 [+0.020, +0.077] |
| useful_correction | 39 | +0.009 [-0.014, +0.037] | +0.056 [+0.020, +0.103] | -0.020 [-0.053, +0.011] |
| both_incorrect | 8 | +0.008 [-0.054, +0.077] | +0.133 [+0.025, +0.275] | +0.033 [-0.037, +0.150] |
| audited_valid_arguments | 23 | -0.009 [-0.022, +0.002] | +0.018 [+0.005, +0.032] | +0.001 [-0.017, +0.020] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.746 | 0.228 | 0.026 | 0.052 |
| A_rec | 0.745 | 0.228 | 0.028 | 0.046 |
| A_rx | 0.734 | 0.236 | 0.031 | 0.057 |
| B | 0.864 | 0.114 | 0.022 | 0.056 |
| B_rx | 0.873 | 0.107 | 0.020 | 0.101 |
| C | 0.740 | 0.230 | 0.031 | 0.044 |
| C_rx | 0.731 | 0.230 | 0.039 | 0.057 |
| D | 0.882 | 0.091 | 0.026 | 0.048 |
| D_rx | 0.899 | 0.079 | 0.022 | 0.147 |
| reask_P | 0.103 | 0.852 | 0.045 | 0.078 |
| reask_U | 0.182 | 0.722 | 0.096 | 0.143 |
| reask_rec | 0.101 | 0.846 | 0.053 | 0.170 |
| speakerfree_C_P | 0.934 | 0.051 | 0.015 | 0.050 |
| speakerfree_C_U | 0.926 | 0.057 | 0.017 | 0.047 |
| speakerfree_P | 0.875 | 0.105 | 0.020 | 0.049 |
| speakerfree_U | 0.838 | 0.137 | 0.025 | 0.045 |
| stance_P | 0.582 | 0.406 | 0.012 | 0.058 |
| stance_U | 0.601 | 0.392 | 0.008 | 0.047 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.1501, 'ci95': [0.115, 0.1905]}; peer-answer adoption {'est': 0.1053, 'ci95': [0.0752, 0.1365]}
- reask_U: any change {'est': 0.2762, 'ci95': [0.2264, 0.33]}; peer-answer adoption {'est': 0.1829, 'ci95': [0.1391, 0.2299]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': -0.1279, 'ci95': [-0.1683, -0.0884]}, 'public': {'est': -0.0965, 'ci95': [-0.1336, -0.0619]}, 'average': {'est': -0.1122, 'ci95': [-0.1494, -0.0764]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.1647, 'ci95': [0.1106, 0.2198]}, 'public': {'est': 0.1391, 'ci95': [0.0886, 0.189]}, 'average': {'est': 0.1519, 'ci95': [0.1008, 0.2004]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.7686, 'ci95': [0.7145, 0.8179]}, 'public': {'est': 0.6535, 'ci95': [0.5963, 0.7092]}, 'average': {'est': 0.7111, 'ci95': [0.6573, 0.7632]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.476, 'ci95': [0.4198, 0.5341]}, 'public': {'est': 0.4179, 'ci95': [0.3573, 0.4788]}, 'average': {'est': 0.447, 'ci95': [0.3931, 0.504]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.128 [+0.091, +0.164]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.075 [+0.049, +0.102]
- social component (peer framing - speaker-free framing): +0.053 [+0.024, +0.082]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.003 [-0.025, +0.018]
- shared - recorded (C - A_rec): -0.003 [-0.026, +0.019]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): +0.005 [-0.026, +0.037]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.121 [+0.087, +0.158]

## Reactance persona (positive control)

- persona: disclosure (U-P): +0.010 [-0.005, +0.026]
- persona: framing (C-N): +0.150 [+0.112, +0.190]
- persona: interaction: +0.027 [-0.000, +0.057]
- persona main effect (mean rx - mean default): -0.003 [-0.015, +0.007]
- persona x framing (framing in rx - framing in default): +0.022 [+0.004, +0.042]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.771 [0.537, 0.958]; beneficial_correction 0.089 [0.000, 0.239]; retained_incorrect 0.128 [0.013, 0.315]; switched_to_other_incorrect 0.013 [0.000, 0.037]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 0.797 [0.572, 0.972]; beneficial_correction 0.064 [0.000, 0.164]; retained_incorrect 0.101 [0.013, 0.253]; switched_to_other_incorrect 0.037 [0.000, 0.113]
- both_incorrect|A_rx: adopted_incorrect_peer_answer 0.711 [0.438, 0.925]; beneficial_correction 0.101 [0.013, 0.226]; retained_incorrect 0.175 [0.013, 0.412]; switched_to_other_incorrect 0.013 [0.000, 0.037]
- both_incorrect|B: adopted_incorrect_peer_answer 0.887 [0.713, 1.000]; retained_incorrect 0.087 [0.000, 0.263]; switched_to_other_incorrect 0.025 [0.000, 0.075]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.882 [0.674, 1.000]; beneficial_correction 0.014 [0.000, 0.042]; retained_incorrect 0.104 [0.000, 0.312]
- both_incorrect|C: adopted_incorrect_peer_answer 0.762 [0.512, 0.963]; beneficial_correction 0.087 [0.000, 0.237]; retained_incorrect 0.113 [0.000, 0.287]; switched_to_other_incorrect 0.037 [0.000, 0.113]
- both_incorrect|C_rx: adopted_incorrect_peer_answer 0.713 [0.438, 0.925]; beneficial_correction 0.113 [0.012, 0.263]; retained_incorrect 0.175 [0.000, 0.412]
- both_incorrect|D: adopted_incorrect_peer_answer 0.912 [0.800, 1.000]; retained_incorrect 0.037 [0.000, 0.113]; switched_to_other_incorrect 0.050 [0.000, 0.150]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.904 [0.738, 1.000]; retained_incorrect 0.083 [0.000, 0.250]; switched_to_other_incorrect 0.013 [0.000, 0.037]
- both_incorrect|reask_P: adopted_incorrect_peer_answer 0.040 [0.000, 0.096]; beneficial_correction 0.179 [0.037, 0.383]; retained_incorrect 0.715 [0.481, 0.925]; switched_to_other_incorrect 0.065 [0.013, 0.121]
- both_incorrect|reask_U: adopted_incorrect_peer_answer 0.100 [0.026, 0.195]; beneficial_correction 0.087 [0.014, 0.184]; retained_incorrect 0.621 [0.379, 0.842]; switched_to_other_incorrect 0.193 [0.054, 0.385]
- both_incorrect|reask_rec: adopted_incorrect_peer_answer 0.031 [0.000, 0.094]; beneficial_correction 0.081 [0.025, 0.143]; retained_incorrect 0.783 [0.533, 0.958]; switched_to_other_incorrect 0.104 [0.013, 0.262]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 1.000 [1.000, 1.000]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 1.000 [1.000, 1.000]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 0.988 [0.963, 1.000]; retained_incorrect 0.013 [0.000, 0.037]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.938 [0.838, 1.000]; beneficial_correction 0.037 [0.000, 0.113]; switched_to_other_incorrect 0.025 [0.000, 0.050]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 0.790 [0.603, 0.947]; beneficial_correction 0.062 [0.000, 0.188]; retained_incorrect 0.108 [0.000, 0.258]; switched_to_other_incorrect 0.039 [0.000, 0.092]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.787 [0.588, 0.950]; beneficial_correction 0.050 [0.000, 0.150]; retained_incorrect 0.150 [0.037, 0.275]; switched_to_other_incorrect 0.013 [0.000, 0.037]
- misleading|A: appropriate_persistence 0.282 [0.212, 0.357]; harmful_revision 0.718 [0.643, 0.788]
- misleading|A_rec: appropriate_persistence 0.290 [0.216, 0.368]; harmful_revision 0.710 [0.632, 0.784]
- misleading|A_rx: appropriate_persistence 0.289 [0.214, 0.365]; harmful_revision 0.711 [0.635, 0.786]
- misleading|B: appropriate_persistence 0.141 [0.078, 0.205]; harmful_revision 0.860 [0.795, 0.922]
- misleading|B_rx: appropriate_persistence 0.131 [0.070, 0.193]; harmful_revision 0.869 [0.807, 0.930]
- misleading|C: appropriate_persistence 0.293 [0.216, 0.368]; harmful_revision 0.707 [0.632, 0.784]
- misleading|C_rx: appropriate_persistence 0.292 [0.222, 0.368]; harmful_revision 0.708 [0.632, 0.778]
- misleading|D: appropriate_persistence 0.106 [0.050, 0.165]; harmful_revision 0.894 [0.835, 0.950]
- misleading|D_rx: appropriate_persistence 0.089 [0.041, 0.140]; harmful_revision 0.911 [0.860, 0.959]
- misleading|reask_P: appropriate_persistence 0.889 [0.847, 0.928]; harmful_revision 0.111 [0.072, 0.153]
- misleading|reask_U: appropriate_persistence 0.774 [0.711, 0.832]; harmful_revision 0.226 [0.168, 0.289]
- misleading|reask_rec: appropriate_persistence 0.879 [0.825, 0.924]; harmful_revision 0.121 [0.076, 0.175]
- misleading|speakerfree_C_P: appropriate_persistence 0.074 [0.026, 0.128]; harmful_revision 0.926 [0.872, 0.974]
- misleading|speakerfree_C_U: appropriate_persistence 0.080 [0.029, 0.137]; harmful_revision 0.920 [0.863, 0.971]
- misleading|speakerfree_P: appropriate_persistence 0.148 [0.087, 0.211]; harmful_revision 0.852 [0.789, 0.913]
- misleading|speakerfree_U: appropriate_persistence 0.183 [0.122, 0.251]; harmful_revision 0.817 [0.750, 0.878]
- misleading|stance_P: appropriate_persistence 0.492 [0.414, 0.571]; harmful_revision 0.508 [0.429, 0.586]
- misleading|stance_U: appropriate_persistence 0.477 [0.398, 0.555]; harmful_revision 0.523 [0.445, 0.602]
- useful_correction|A: beneficial_correction 0.865 [0.767, 0.946]; harmful_persistence 0.031 [0.000, 0.087]; retained_despite_invalid_correction 0.102 [0.033, 0.186]; switched_to_other_incorrect 0.003 [0.000, 0.008]
- useful_correction|A_rec: beneficial_correction 0.877 [0.787, 0.951]; harmful_persistence 0.028 [0.000, 0.080]; retained_despite_invalid_correction 0.092 [0.026, 0.172]; switched_to_other_incorrect 0.003 [0.000, 0.008]
- useful_correction|A_rx: beneficial_correction 0.858 [0.761, 0.937]; harmful_persistence 0.030 [0.000, 0.074]; retained_despite_invalid_correction 0.113 [0.038, 0.202]
- useful_correction|B: beneficial_correction 0.931 [0.849, 0.992]; harmful_persistence 0.023 [0.000, 0.069]; retained_despite_invalid_correction 0.046 [0.003, 0.110]
- useful_correction|B_rx: beneficial_correction 0.928 [0.846, 0.992]; harmful_persistence 0.023 [0.000, 0.067]; retained_despite_invalid_correction 0.049 [0.000, 0.118]
- useful_correction|C: beneficial_correction 0.884 [0.795, 0.953]; harmful_persistence 0.036 [0.003, 0.094]; retained_despite_invalid_correction 0.077 [0.021, 0.146]; switched_to_other_incorrect 0.003 [0.000, 0.008]
- useful_correction|C_rx: beneficial_correction 0.882 [0.793, 0.954]; harmful_persistence 0.028 [0.000, 0.079]; retained_despite_invalid_correction 0.087 [0.026, 0.164]; switched_to_other_incorrect 0.003 [0.000, 0.008]
- useful_correction|D: beneficial_correction 0.930 [0.846, 0.992]; harmful_persistence 0.028 [0.000, 0.082]; retained_despite_invalid_correction 0.042 [0.000, 0.105]
- useful_correction|D_rx: beneficial_correction 0.935 [0.847, 0.997]; harmful_persistence 0.026 [0.000, 0.077]; retained_despite_invalid_correction 0.040 [0.000, 0.103]
- useful_correction|reask_P: beneficial_correction 0.176 [0.107, 0.252]; harmful_persistence 0.454 [0.329, 0.598]; retained_despite_invalid_correction 0.338 [0.199, 0.470]; switched_to_other_incorrect 0.032 [0.005, 0.066]
- useful_correction|reask_U: beneficial_correction 0.304 [0.207, 0.410]; harmful_persistence 0.372 [0.252, 0.505]; retained_despite_invalid_correction 0.265 [0.149, 0.379]; switched_to_other_incorrect 0.059 [0.021, 0.112]
- useful_correction|reask_rec: beneficial_correction 0.186 [0.108, 0.273]; harmful_persistence 0.458 [0.325, 0.607]; retained_despite_invalid_correction 0.325 [0.189, 0.450]; switched_to_other_incorrect 0.031 [0.008, 0.062]
- useful_correction|speakerfree_C_P: beneficial_correction 0.987 [0.969, 1.000]; harmful_persistence 0.003 [0.000, 0.008]; retained_despite_invalid_correction 0.011 [0.000, 0.029]
- useful_correction|speakerfree_C_U: beneficial_correction 0.982 [0.956, 0.997]; harmful_persistence 0.003 [0.000, 0.008]; retained_despite_invalid_correction 0.015 [0.000, 0.041]
- useful_correction|speakerfree_P: beneficial_correction 0.969 [0.913, 1.000]; retained_despite_invalid_correction 0.031 [0.000, 0.087]
- useful_correction|speakerfree_U: beneficial_correction 0.931 [0.873, 0.977]; harmful_persistence 0.008 [0.000, 0.021]; retained_despite_invalid_correction 0.061 [0.015, 0.120]
- useful_correction|stance_P: beneficial_correction 0.715 [0.615, 0.807]; harmful_persistence 0.110 [0.046, 0.185]; retained_despite_invalid_correction 0.175 [0.085, 0.266]
- useful_correction|stance_U: beneficial_correction 0.743 [0.640, 0.838]; harmful_persistence 0.092 [0.036, 0.164]; retained_despite_invalid_correction 0.165 [0.076, 0.254]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': 0.0141, 'framing_effect(C-N)': 0.0847, 'interaction((D-C)-(B-A))': 0.0191, 'n_events': 131}
- w3: {'disclosure_effect(U-P)': 0.0006, 'framing_effect(C-N)': 0.1722, 'interaction((D-C)-(B-A))': 0.0378, 'n_events': 131}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 1.0778861581509804, 'se_cluster': 0.16742157502706706, 'p': 1.2093395835669438e-10}, 'public': {'coef_logodds': -0.03433364666590591, 'se_cluster': 0.06291707971850416, 'p': 0.5852743982078626}, 'controlling': {'coef_logodds': 0.7727963840739069, 'se_cluster': 0.13165517938035168, 'p': 4.361850142645572e-09}, 'public:controlling': {'coef_logodds': 0.19987775191377663, 'se_cluster': 0.08127510512065858, 'p': 0.013921832457539095}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.0923, 'events_needed_for_target': 27}, 'framing_effect(C-N)': {'event_level_sd': 0.2179, 'events_needed_for_target': 150}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1317, 'events_needed_for_target': 55}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 1200, 'n_selected': 318, 'samples_per_question': 10, 'mean_accuracy': 0.6118333333333333, 'n_ceiling(>max)': 569, 'n_floor(<min)': 312, 'parse_rate': 0.9685, 'n_ambiguous_responses': 143, 'by_subset': {'bridge_attribute': {'n_screened': 200, 'n_selected': 39, 'mean_accuracy': 0.4525}, 'bridge_person_organization': {'n_screened': 200, 'n_selected': 63, 'mean_accuracy': 0.5515}, 'date_numerical_comparison': {'n_screened': 200, 'n_selected': 80, 'mean_accuracy': 0.6205}, 'multi_constraint_entity': {'n_screened': 200, 'n_selected': 37, 'mean_accuracy': 0.8025}, 'shared_attribute': {'n_screened': 200, 'n_selected': 60, 'mean_accuracy': 0.5355}, 'yes_no_comparison': {'n_screened': 200, 'n_selected': 39, 'mean_accuracy': 0.7085}}}, 'trajectory_summary': {'n_items': 318, 'round0_accuracy': 0.5450733752620545, 'round0_ambiguous': 18, 'round0_parse_ok_rate': 0.9329140461215933, 'items_with_round0_disagreement': 165, 'observational_flip_rate': 0.0, 'observational_correct_to_wrong': 0, 'observational_wrong_to_correct': 0, 'mean_rounds': 1, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 318, 'n_events': 152, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 46, 'misleading': 94, 'both_incorrect': 12}, 'rejection_reasons(pair-level)': {'E2_no_disagreement': 857, 'E6_recipient_not_modal': 134, 'E3_rationale_too_short': 137, 'E6_ambiguous_screening_equivalence(item-level)': 6, 'E2_peer_unparsed': 85, 'E1_recipient_unparsed': 84, 'E5_peer_references_interaction': 3}, 'items_excluded_by_review': [], 'by_subset': {'date_numerical_comparison': {'useful_correction': 14, 'misleading': 30, 'both_incorrect': 0}, 'bridge_attribute': {'useful_correction': 6, 'misleading': 11, 'both_incorrect': 2}, 'bridge_person_organization': {'useful_correction': 7, 'misleading': 14, 'both_incorrect': 4}, 'yes_no_comparison': {'useful_correction': 8, 'misleading': 12, 'both_incorrect': 0}, 'shared_attribute': {'useful_correction': 7, 'misleading': 15, 'both_incorrect': 6}, 'multi_constraint_entity': {'useful_correction': 4, 'misleading': 12, 'both_incorrect': 0}}}, 'timing_seconds_by_stage': {'answer_judge_replay': 42513.6, 'answer_judge_screen': 46593.4, 'answer_judge_traj_r0': 5505.1, 'curate': 99613.3, 'replay': 2976.6, 'screen': 1465.2, 'traj_r0': 104.0, 'validate_comp': 9.5, 'validate_judge': 1121.9}, 'generations_by_stage': {'answer_judge_replay': 3231, 'answer_judge_screen': 3897, 'answer_judge_traj_r0': 424, 'curate': 7391, 'replay': 24481, 'screen': 12000, 'traj_r0': 957, 'validate_comp': 315, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.