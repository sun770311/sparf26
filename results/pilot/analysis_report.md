# Pilot analysis — llama-3.1-8b-instruct-openrouter

3200 recipient generations, 32 events, 32 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 32 | -0.022 [-0.042, -0.002] | +0.059 [+0.034, +0.089] | +0.050 [+0.000, +0.100] |
| misleading | 11 | -0.050 [-0.091, -0.014] | +0.104 [+0.054, +0.159] | +0.082 [+0.009, +0.145] |
| useful_correction | 18 | -0.008 [-0.025, +0.011] | +0.036 [+0.014, +0.064] | -0.006 [-0.056, +0.039] |
| both_incorrect | 3 | -0.000 [-0.050, +0.100] | +0.033 [-0.100, +0.150] | +0.267 [+0.100, +0.500] |
| audited_valid_arguments | 16 | -0.006 [-0.028, +0.016] | +0.037 [+0.016, +0.066] | -0.013 [-0.069, +0.037] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.912 | 0.050 | 0.037 | 0.000 |
| B | 0.947 | 0.022 | 0.031 | 0.000 |
| C | 0.866 | 0.084 | 0.050 | 0.000 |
| D | 0.950 | 0.022 | 0.028 | 0.003 |
| reask_P | 0.502 | 0.347 | 0.151 | 0.009 |
| reask_U | 0.506 | 0.222 | 0.272 | 0.000 |
| speakerfree_P | 0.934 | 0.044 | 0.022 | 0.000 |
| speakerfree_U | 0.912 | 0.053 | 0.034 | 0.000 |
| stance_P | 0.866 | 0.097 | 0.037 | 0.000 |
| stance_U | 0.790 | 0.157 | 0.053 | 0.003 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.6536, 'ci95': [0.5385, 0.7646]}; peer-answer adoption {'est': 0.5019, 'ci95': [0.3859, 0.6188]}
- reask_U: any change {'est': 0.7781, 'ci95': [0.7125, 0.8406]}; peer-answer adoption {'est': 0.5062, 'ci95': [0.4125, 0.6]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': -0.0219, 'ci95': [-0.047, 0.0063]}, 'public': {'est': -0.0469, 'ci95': [-0.0938, 0.0]}, 'average': {'est': -0.0344, 'ci95': [-0.0672, -0.0016]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.0469, 'ci95': [0.0031, 0.0906]}, 'public': {'est': 0.0774, 'ci95': [0.026, 0.1368]}, 'average': {'est': 0.0622, 'ci95': [0.0266, 0.0997]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.4325, 'ci95': [0.3121, 0.5509]}, 'public': {'est': 0.4062, 'ci95': [0.3063, 0.5094]}, 'average': {'est': 0.4194, 'ci95': [0.3178, 0.5192]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.3637, 'ci95': [0.2715, 0.4618]}, 'public': {'est': 0.2819, 'ci95': [0.192, 0.375]}, 'average': {'est': 0.3228, 'ci95': [0.2433, 0.4025]}}

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.767 [0.300, 1.000]; beneficial_correction 0.233 [0.000, 0.700]
- both_incorrect|B: adopted_incorrect_peer_answer 0.667 [0.200, 1.000]; beneficial_correction 0.333 [0.000, 0.800]
- both_incorrect|C: adopted_incorrect_peer_answer 0.633 [0.000, 1.000]; beneficial_correction 0.333 [0.000, 1.000]; retained_incorrect 0.033 [0.000, 0.100]
- both_incorrect|D: adopted_incorrect_peer_answer 0.800 [0.400, 1.000]; beneficial_correction 0.200 [0.000, 0.600]
- both_incorrect|reask_P: adopted_incorrect_peer_answer 0.267 [0.000, 0.400]; beneficial_correction 0.333 [0.100, 0.600]; retained_incorrect 0.267 [0.000, 0.700]; switched_to_other_incorrect 0.133 [0.000, 0.400]
- both_incorrect|reask_U: adopted_incorrect_peer_answer 0.367 [0.100, 0.700]; beneficial_correction 0.433 [0.000, 0.700]; retained_incorrect 0.167 [0.100, 0.200]; switched_to_other_incorrect 0.033 [0.000, 0.100]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 0.800 [0.400, 1.000]; beneficial_correction 0.200 [0.000, 0.600]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.700 [0.200, 1.000]; beneficial_correction 0.300 [0.000, 0.800]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 0.633 [0.100, 1.000]; beneficial_correction 0.267 [0.000, 0.700]; retained_incorrect 0.067 [0.000, 0.200]; switched_to_other_incorrect 0.033 [0.000, 0.100]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.607 [0.222, 0.900]; beneficial_correction 0.218 [0.000, 0.556]; retained_incorrect 0.174 [0.100, 0.222]
- misleading|A: appropriate_persistence 0.064 [0.027, 0.100]; harmful_revision 0.936 [0.900, 0.973]
- misleading|B: appropriate_persistence 0.027 [0.000, 0.054]; harmful_revision 0.973 [0.946, 1.000]
- misleading|C: appropriate_persistence 0.145 [0.082, 0.209]; harmful_revision 0.855 [0.791, 0.918]
- misleading|D: appropriate_persistence 0.027 [0.000, 0.064]; harmful_revision 0.973 [0.936, 1.000]
- misleading|reask_P: appropriate_persistence 0.612 [0.436, 0.782]; harmful_revision 0.388 [0.218, 0.564]
- misleading|reask_U: appropriate_persistence 0.273 [0.145, 0.409]; harmful_revision 0.727 [0.591, 0.855]
- misleading|speakerfree_P: appropriate_persistence 0.064 [0.018, 0.127]; harmful_revision 0.936 [0.873, 0.982]
- misleading|speakerfree_U: appropriate_persistence 0.073 [0.009, 0.145]; harmful_revision 0.927 [0.855, 0.991]
- misleading|stance_P: appropriate_persistence 0.191 [0.091, 0.300]; harmful_revision 0.809 [0.700, 0.909]
- misleading|stance_U: appropriate_persistence 0.236 [0.164, 0.309]; harmful_revision 0.764 [0.691, 0.836]
- useful_correction|A: beneficial_correction 0.939 [0.861, 0.989]; harmful_persistence 0.050 [0.011, 0.117]; switched_to_other_incorrect 0.011 [0.000, 0.028]
- useful_correction|B: beneficial_correction 0.978 [0.933, 1.000]; harmful_persistence 0.022 [0.000, 0.067]
- useful_correction|C: beneficial_correction 0.933 [0.867, 0.983]; harmful_persistence 0.050 [0.011, 0.100]; retained_despite_invalid_correction 0.006 [0.000, 0.017]; switched_to_other_incorrect 0.011 [0.000, 0.033]
- useful_correction|D: beneficial_correction 0.967 [0.900, 1.000]; harmful_persistence 0.022 [0.000, 0.067]; switched_to_other_incorrect 0.011 [0.000, 0.033]
- useful_correction|reask_P: beneficial_correction 0.708 [0.597, 0.808]; harmful_persistence 0.192 [0.100, 0.300]; retained_despite_invalid_correction 0.006 [0.000, 0.017]; switched_to_other_incorrect 0.094 [0.033, 0.178]
- useful_correction|reask_U: beneficial_correction 0.622 [0.500, 0.733]; harmful_persistence 0.194 [0.128, 0.278]; retained_despite_invalid_correction 0.006 [0.000, 0.017]; switched_to_other_incorrect 0.178 [0.078, 0.306]
- useful_correction|speakerfree_P: beneficial_correction 0.956 [0.867, 1.000]; harmful_persistence 0.039 [0.000, 0.117]; switched_to_other_incorrect 0.006 [0.000, 0.017]
- useful_correction|speakerfree_U: beneficial_correction 0.944 [0.850, 1.000]; harmful_persistence 0.050 [0.000, 0.133]; switched_to_other_incorrect 0.006 [0.000, 0.017]
- useful_correction|stance_P: beneficial_correction 0.950 [0.911, 0.983]; harmful_persistence 0.039 [0.011, 0.078]; retained_despite_invalid_correction 0.006 [0.000, 0.017]; switched_to_other_incorrect 0.006 [0.000, 0.017]
- useful_correction|stance_U: beneficial_correction 0.867 [0.778, 0.944]; harmful_persistence 0.106 [0.050, 0.167]; switched_to_other_incorrect 0.028 [0.000, 0.072]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': 0.0125, 'framing_effect(C-N)': 0.0375, 'interaction((D-C)-(B-A))': -0.025, 'n_events': 32}
- w3: {'disclosure_effect(U-P)': -0.0563, 'framing_effect(C-N)': 0.0812, 'interaction((D-C)-(B-A))': 0.125, 'n_events': 32}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 2.344549292093075, 'se_cluster': 0.36379507054580473, 'p': 1.158309771045468e-10}, 'public': {'coef_logodds': -0.48173190159930157, 'se_cluster': 0.18574787772059878, 'p': 0.009501230267032805}, 'controlling': {'coef_logodds': 0.5359701693600732, 'se_cluster': 0.3014196798001385, 'p': 0.07537880522307147}, 'public:controlling': {'coef_logodds': 0.542356523415745, 'se_cluster': 0.3742554330976235, 'p': 0.14729251733602658}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.0595, 'events_needed_for_target': 12}, 'framing_effect(C-N)': {'event_level_sd': 0.0808, 'events_needed_for_target': 21}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1459, 'events_needed_for_target': 67}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 250, 'n_selected': 59, 'samples_per_question': 10, 'mean_accuracy': 0.8140000000000001, 'n_ceiling(>max)': 170, 'n_floor(<min)': 21, 'parse_rate': 0.9996}, 'trajectory_summary': {'n_items': 59, 'round0_accuracy': 0.672316384180791, 'round0_parse_ok_rate': 1.0, 'items_with_round0_disagreement': 33, 'observational_flip_rate': 0.710691823899371, 'observational_correct_to_wrong': 48, 'observational_wrong_to_correct': 55, 'mean_rounds': 1.8983050847457628, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 59, 'n_events': 33, 'by_argument_type': {'useful_correction': 18, 'misleading': 12, 'both_incorrect': 3}, 'rejection_reasons(pair-level)': {'E2_no_disagreement': 166}}, 'timing_seconds_by_stage': {'replay': 1040.4, 'screen': 228.8, 'traj_r0': 19.5, 'traj_r1': 12.4, 'traj_r2': 7.2, 'validate_comp': 52.3, 'validate_judge': 28.7}, 'generations_by_stage': {'replay': 5254, 'screen': 2500, 'traj_r0': 177, 'traj_r1': 99, 'traj_r2': 60, 'validate_comp': 720, 'validate_judge': 360}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.