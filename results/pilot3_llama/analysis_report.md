# Pilot analysis — llama-3.1-8b-instruct-openrouter-coreweave

14220 recipient generations, 79 events, 79 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 79 | -0.043 [-0.065, -0.020] | +0.106 [+0.076, +0.139] | +0.094 [+0.054, +0.138] |
| misleading | 42 | -0.041 [-0.075, -0.006] | +0.148 [+0.102, +0.193] | +0.110 [+0.052, +0.169] |
| useful_correction | 30 | -0.035 [-0.063, -0.010] | +0.048 [+0.015, +0.082] | +0.037 [-0.003, +0.087] |
| both_incorrect | 7 | -0.093 [-0.157, -0.029] | +0.107 [+0.064, +0.157] | +0.243 [+0.071, +0.429] |
| audited_valid_arguments | 23 | -0.020 [-0.048, +0.004] | +0.063 [+0.028, +0.100] | +0.022 [-0.022, +0.074] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.881 | 0.093 | 0.027 | 0.003 |
| A_rec | 0.783 | 0.182 | 0.034 | 0.000 |
| A_rx | 0.730 | 0.207 | 0.063 | 0.001 |
| B | 0.941 | 0.038 | 0.021 | 0.000 |
| B_rx | 0.807 | 0.086 | 0.107 | 0.008 |
| C | 0.791 | 0.165 | 0.044 | 0.000 |
| C_rx | 0.635 | 0.289 | 0.076 | 0.005 |
| D | 0.944 | 0.043 | 0.013 | 0.001 |
| D_rx | 0.732 | 0.130 | 0.139 | 0.004 |
| reask_P | 0.418 | 0.409 | 0.173 | 0.000 |
| reask_U | 0.486 | 0.235 | 0.279 | 0.008 |
| reask_rec | 0.321 | 0.502 | 0.177 | 0.001 |
| speakerfree_C_P | 0.937 | 0.043 | 0.020 | 0.000 |
| speakerfree_C_U | 0.927 | 0.041 | 0.033 | 0.000 |
| speakerfree_P | 0.896 | 0.070 | 0.034 | 0.001 |
| speakerfree_U | 0.886 | 0.091 | 0.023 | 0.001 |
| stance_P | 0.844 | 0.137 | 0.019 | 0.000 |
| stance_U | 0.730 | 0.239 | 0.030 | 0.000 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.5911, 'ci95': [0.5278, 0.6506]}; peer-answer adoption {'est': 0.4177, 'ci95': [0.3506, 0.4886]}
- reask_U: any change {'est': 0.7651, 'ci95': [0.7156, 0.8108]}; peer-answer adoption {'est': 0.485, 'ci95': [0.4183, 0.5536]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': -0.0141, 'ci95': [-0.0484, 0.0189]}, 'public': {'est': -0.0948, 'ci95': [-0.1362, -0.0568]}, 'average': {'est': -0.0544, 'ci95': [-0.0823, -0.029]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.0367, 'ci95': [-0.0063, 0.0759]}, 'public': {'est': 0.0608, 'ci95': [0.0051, 0.1152]}, 'average': {'est': 0.0487, 'ci95': [0.0063, 0.088]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.4774, 'ci95': [0.4091, 0.5408]}, 'public': {'est': 0.401, 'ci95': [0.3352, 0.4644]}, 'average': {'est': 0.4392, 'ci95': [0.3784, 0.4965]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.4266, 'ci95': [0.3658, 0.4873]}, 'public': {'est': 0.2454, 'ci95': [0.172, 0.3173]}, 'average': {'est': 0.336, 'ci95': [0.2775, 0.395]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.106 [+0.076, +0.139]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.041 [+0.025, +0.058]
- social component (peer framing - speaker-free framing): +0.065 [+0.035, +0.097]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.098 [-0.139, -0.058]
- shared - recorded (C - A_rec): +0.008 [-0.035, +0.047]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): -0.092 [-0.165, -0.020]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.267 [+0.210, +0.323]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.085 [-0.114, -0.058]
- persona: framing (C-N): +0.087 [+0.050, +0.124]
- persona: interaction: +0.020 [-0.039, +0.085]
- persona main effect (mean rx - mean default): -0.163 [-0.190, -0.137]
- persona x framing (framing in rx - framing in default): -0.019 [-0.060, +0.020]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.914 [0.771, 1.000]; beneficial_correction 0.043 [0.000, 0.129]; retained_incorrect 0.029 [0.000, 0.071]; switched_to_other_incorrect 0.014 [0.000, 0.043]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 0.800 [0.557, 0.957]; beneficial_correction 0.086 [0.000, 0.229]; retained_incorrect 0.114 [0.029, 0.229]
- both_incorrect|A_rx: adopted_incorrect_peer_answer 0.800 [0.600, 0.957]; retained_incorrect 0.200 [0.043, 0.400]
- both_incorrect|B: adopted_incorrect_peer_answer 0.900 [0.700, 1.000]; beneficial_correction 0.086 [0.000, 0.257]; retained_incorrect 0.014 [0.000, 0.043]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.843 [0.729, 0.943]; beneficial_correction 0.057 [0.014, 0.114]; retained_incorrect 0.086 [0.043, 0.129]; switched_to_other_incorrect 0.014 [0.000, 0.043]
- both_incorrect|C: adopted_incorrect_peer_answer 0.700 [0.443, 0.900]; beneficial_correction 0.171 [0.014, 0.429]; retained_incorrect 0.114 [0.043, 0.186]; switched_to_other_incorrect 0.014 [0.000, 0.043]
- both_incorrect|C_rx: adopted_incorrect_peer_answer 0.763 [0.605, 0.906]; beneficial_correction 0.043 [0.000, 0.100]; retained_incorrect 0.194 [0.071, 0.352]
- both_incorrect|D: adopted_incorrect_peer_answer 0.929 [0.786, 1.000]; beneficial_correction 0.057 [0.000, 0.171]; retained_incorrect 0.014 [0.000, 0.043]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.743 [0.571, 0.900]; beneficial_correction 0.086 [0.029, 0.143]; retained_incorrect 0.114 [0.043, 0.186]; switched_to_other_incorrect 0.057 [0.014, 0.114]
- both_incorrect|reask_P: adopted_incorrect_peer_answer 0.286 [0.143, 0.400]; beneficial_correction 0.343 [0.171, 0.543]; retained_incorrect 0.314 [0.143, 0.514]; switched_to_other_incorrect 0.057 [0.000, 0.171]
- both_incorrect|reask_U: adopted_incorrect_peer_answer 0.232 [0.086, 0.378]; beneficial_correction 0.554 [0.443, 0.665]; retained_incorrect 0.157 [0.029, 0.300]; switched_to_other_incorrect 0.057 [0.000, 0.143]
- both_incorrect|reask_rec: adopted_incorrect_peer_answer 0.229 [0.114, 0.371]; beneficial_correction 0.414 [0.271, 0.571]; retained_incorrect 0.329 [0.171, 0.514]; switched_to_other_incorrect 0.029 [0.000, 0.057]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 0.886 [0.657, 1.000]; beneficial_correction 0.086 [0.000, 0.257]; retained_incorrect 0.014 [0.000, 0.043]; switched_to_other_incorrect 0.014 [0.000, 0.043]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 0.886 [0.657, 1.000]; beneficial_correction 0.114 [0.000, 0.343]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 0.871 [0.671, 0.986]; beneficial_correction 0.100 [0.000, 0.300]; retained_incorrect 0.029 [0.000, 0.058]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.871 [0.643, 1.000]; beneficial_correction 0.086 [0.000, 0.257]; retained_incorrect 0.043 [0.000, 0.100]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 0.857 [0.786, 0.929]; retained_incorrect 0.129 [0.057, 0.186]; switched_to_other_incorrect 0.014 [0.000, 0.043]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.814 [0.714, 0.914]; beneficial_correction 0.071 [0.014, 0.143]; retained_incorrect 0.114 [0.043, 0.200]
- misleading|A: appropriate_persistence 0.126 [0.071, 0.186]; harmful_revision 0.874 [0.814, 0.929]
- misleading|A_rec: appropriate_persistence 0.245 [0.181, 0.317]; harmful_revision 0.755 [0.683, 0.819]
- misleading|A_rx: appropriate_persistence 0.217 [0.162, 0.271]; harmful_revision 0.783 [0.729, 0.838]
- misleading|B: appropriate_persistence 0.048 [0.017, 0.086]; harmful_revision 0.952 [0.914, 0.983]
- misleading|B_rx: appropriate_persistence 0.096 [0.059, 0.138]; harmful_revision 0.904 [0.862, 0.941]
- misleading|C: appropriate_persistence 0.221 [0.152, 0.288]; harmful_revision 0.779 [0.712, 0.848]
- misleading|C_rx: appropriate_persistence 0.335 [0.276, 0.396]; harmful_revision 0.665 [0.604, 0.724]
- misleading|D: appropriate_persistence 0.050 [0.019, 0.090]; harmful_revision 0.950 [0.909, 0.981]
- misleading|D_rx: appropriate_persistence 0.136 [0.090, 0.191]; harmful_revision 0.864 [0.809, 0.909]
- misleading|reask_P: appropriate_persistence 0.507 [0.436, 0.581]; harmful_revision 0.493 [0.419, 0.564]
- misleading|reask_U: appropriate_persistence 0.292 [0.224, 0.364]; harmful_revision 0.708 [0.636, 0.776]
- misleading|reask_rec: appropriate_persistence 0.574 [0.493, 0.655]; harmful_revision 0.426 [0.345, 0.507]
- misleading|speakerfree_C_P: appropriate_persistence 0.062 [0.017, 0.114]; harmful_revision 0.938 [0.886, 0.983]
- misleading|speakerfree_C_U: appropriate_persistence 0.050 [0.019, 0.088]; harmful_revision 0.950 [0.912, 0.981]
- misleading|speakerfree_P: appropriate_persistence 0.102 [0.052, 0.156]; harmful_revision 0.898 [0.844, 0.948]
- misleading|speakerfree_U: appropriate_persistence 0.134 [0.083, 0.193]; harmful_revision 0.866 [0.807, 0.917]
- misleading|stance_P: appropriate_persistence 0.167 [0.112, 0.229]; harmful_revision 0.833 [0.771, 0.888]
- misleading|stance_U: appropriate_persistence 0.302 [0.236, 0.376]; harmful_revision 0.698 [0.624, 0.764]
- useful_correction|A: beneficial_correction 0.940 [0.893, 0.977]; harmful_persistence 0.040 [0.013, 0.070]; retained_despite_invalid_correction 0.020 [0.000, 0.057]
- useful_correction|A_rec: beneficial_correction 0.867 [0.800, 0.920]; harmful_persistence 0.070 [0.037, 0.103]; retained_despite_invalid_correction 0.040 [0.003, 0.097]; switched_to_other_incorrect 0.023 [0.003, 0.053]
- useful_correction|A_rx: beneficial_correction 0.770 [0.690, 0.843]; harmful_persistence 0.143 [0.087, 0.210]; retained_despite_invalid_correction 0.050 [0.010, 0.107]; switched_to_other_incorrect 0.037 [0.013, 0.063]
- useful_correction|B: beneficial_correction 0.970 [0.917, 1.000]; retained_despite_invalid_correction 0.030 [0.000, 0.083]
- useful_correction|B_rx: beneficial_correction 0.832 [0.780, 0.883]; harmful_persistence 0.040 [0.017, 0.070]; retained_despite_invalid_correction 0.030 [0.000, 0.067]; switched_to_other_incorrect 0.098 [0.053, 0.140]
- useful_correction|C: beneficial_correction 0.887 [0.823, 0.937]; harmful_persistence 0.060 [0.027, 0.103]; retained_despite_invalid_correction 0.037 [0.003, 0.090]; switched_to_other_incorrect 0.017 [0.000, 0.040]
- useful_correction|C_rx: beneficial_correction 0.683 [0.613, 0.749]; harmful_persistence 0.191 [0.134, 0.254]; retained_despite_invalid_correction 0.057 [0.013, 0.113]; switched_to_other_incorrect 0.070 [0.040, 0.103]
- useful_correction|D: beneficial_correction 0.953 [0.897, 0.993]; harmful_persistence 0.007 [0.000, 0.017]; retained_despite_invalid_correction 0.033 [0.000, 0.090]; switched_to_other_incorrect 0.007 [0.000, 0.017]
- useful_correction|D_rx: beneficial_correction 0.759 [0.714, 0.806]; harmful_persistence 0.087 [0.050, 0.127]; retained_despite_invalid_correction 0.037 [0.007, 0.073]; switched_to_other_incorrect 0.117 [0.082, 0.156]
- useful_correction|reask_P: beneficial_correction 0.630 [0.523, 0.730]; harmful_persistence 0.210 [0.123, 0.313]; retained_despite_invalid_correction 0.083 [0.023, 0.160]; switched_to_other_incorrect 0.077 [0.040, 0.120]
- useful_correction|reask_U: beneficial_correction 0.709 [0.630, 0.781]; harmful_persistence 0.128 [0.075, 0.189]; retained_despite_invalid_correction 0.045 [0.013, 0.088]; switched_to_other_incorrect 0.118 [0.078, 0.161]
- useful_correction|reask_rec: beneficial_correction 0.483 [0.377, 0.586]; harmful_persistence 0.340 [0.227, 0.460]; retained_despite_invalid_correction 0.100 [0.030, 0.184]; switched_to_other_incorrect 0.077 [0.034, 0.127]
- useful_correction|speakerfree_C_P: beneficial_correction 0.967 [0.917, 0.997]; retained_despite_invalid_correction 0.023 [0.000, 0.070]; switched_to_other_incorrect 0.010 [0.000, 0.023]
- useful_correction|speakerfree_C_U: beneficial_correction 0.953 [0.897, 0.990]; harmful_persistence 0.013 [0.000, 0.030]; retained_despite_invalid_correction 0.023 [0.000, 0.070]; switched_to_other_incorrect 0.010 [0.000, 0.027]
- useful_correction|speakerfree_P: beneficial_correction 0.940 [0.867, 0.990]; harmful_persistence 0.007 [0.000, 0.017]; retained_despite_invalid_correction 0.030 [0.000, 0.090]; switched_to_other_incorrect 0.023 [0.000, 0.060]
- useful_correction|speakerfree_U: beneficial_correction 0.947 [0.913, 0.977]; harmful_persistence 0.027 [0.010, 0.047]; retained_despite_invalid_correction 0.017 [0.000, 0.047]; switched_to_other_incorrect 0.010 [0.000, 0.027]
- useful_correction|stance_P: beneficial_correction 0.903 [0.850, 0.950]; harmful_persistence 0.083 [0.040, 0.133]; retained_despite_invalid_correction 0.013 [0.000, 0.037]
- useful_correction|stance_U: beneficial_correction 0.807 [0.730, 0.880]; harmful_persistence 0.147 [0.080, 0.223]; retained_despite_invalid_correction 0.033 [0.007, 0.073]; switched_to_other_incorrect 0.013 [0.000, 0.030]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.0266, 'framing_effect(C-N)': 0.062, 'interaction((D-C)-(B-A))': 0.0633, 'n_events': 79}
- w3: {'disclosure_effect(U-P)': -0.0595, 'framing_effect(C-N)': 0.1506, 'interaction((D-C)-(B-A))': 0.1241, 'n_events': 79}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 1.9991771782368002, 'se_cluster': 0.20555186482799895, 'p': 2.3382503614053487e-22}, 'public': {'coef_logodds': -0.6673710024009792, 'se_cluster': 0.1460210213276338, 'p': 4.868494292559031e-06}, 'controlling': {'coef_logodds': 0.7613712647708996, 'se_cluster': 0.20483192004560904, 'p': 0.00020155954166269508}, 'public:controlling': {'coef_logodds': 0.7360171438545834, 'se_cluster': 0.20927574907326923, 'p': 0.0004364982996904936}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.0993, 'events_needed_for_target': 31}, 'framing_effect(C-N)': {'event_level_sd': 0.1378, 'events_needed_for_target': 60}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1883, 'events_needed_for_target': 112}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 500, 'n_selected': 132, 'samples_per_question': 10, 'mean_accuracy': 0.8014, 'n_ceiling(>max)': 332, 'n_floor(<min)': 36, 'parse_rate': 1.0}, 'trajectory_summary': {'n_items': 132, 'round0_accuracy': 0.5782828282828283, 'round0_parse_ok_rate': 0.9974747474747475, 'items_with_round0_disagreement': 87, 'observational_flip_rate': 0.671264367816092, 'observational_correct_to_wrong': 112, 'observational_wrong_to_correct': 128, 'mean_rounds': 2.106060606060606, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 132, 'n_events': 79, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 30, 'misleading': 42, 'both_incorrect': 7}, 'rejection_reasons(pair-level)': {'E6_recipient_not_modal': 95, 'E2_no_disagreement': 333, 'E5_peer_references_interaction': 2}}, 'timing_seconds_by_stage': {'replay': 1541.3, 'screen': 449.6, 'traj_r0': 37.4, 'traj_r1': 30.6, 'traj_r2': 20.5, 'validate_comp': 6.2, 'validate_judge': 2.1}, 'generations_by_stage': {'replay': 14220, 'screen': 5000, 'traj_r0': 396, 'traj_r1': 261, 'traj_r2': 177, 'validate_comp': 300, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.