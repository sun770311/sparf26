# Pilot analysis — qwen3.5-9b-deepinfra-bf16-nothink

5760 recipient generations, 32 events, 32 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 32 | -0.035 [-0.081, +0.010] | +0.127 [+0.069, +0.182] | +0.112 [+0.006, +0.210] |
| misleading | 23 | -0.043 [-0.100, +0.012] | +0.152 [+0.088, +0.218] | +0.112 [-0.009, +0.234] |
| useful_correction | 8 | +0.001 [-0.076, +0.083] | +0.086 [-0.044, +0.201] | +0.095 [-0.135, +0.289] |
| both_incorrect | 1 | -0.125 [+nan, +nan] | -0.125 [+nan, +nan] | +0.250 [+nan, +nan] |
| audited_valid_arguments | 7 | -0.028 [-0.097, +0.038] | +0.084 [-0.064, +0.219] | +0.109 [-0.165, +0.326] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.430 | 0.549 | 0.021 | 0.084 |
| A_rec | 0.290 | 0.697 | 0.013 | 0.062 |
| A_rx | 0.235 | 0.755 | 0.010 | 0.069 |
| B | 0.507 | 0.469 | 0.024 | 0.081 |
| B_rx | 0.141 | 0.833 | 0.026 | 0.028 |
| C | 0.341 | 0.642 | 0.017 | 0.066 |
| C_rx | 0.220 | 0.770 | 0.010 | 0.047 |
| D | 0.523 | 0.456 | 0.020 | 0.069 |
| D_rx | 0.133 | 0.851 | 0.016 | 0.037 |
| reask_P | 0.137 | 0.853 | 0.010 | 0.066 |
| reask_U | 0.118 | 0.865 | 0.017 | 0.075 |
| reask_rec | 0.096 | 0.890 | 0.013 | 0.059 |
| speakerfree_C_P | 0.895 | 0.092 | 0.013 | 0.019 |
| speakerfree_C_U | 0.821 | 0.179 | 0.000 | 0.041 |
| speakerfree_P | 0.618 | 0.365 | 0.017 | 0.100 |
| speakerfree_U | 0.517 | 0.467 | 0.017 | 0.062 |
| stance_P | 0.226 | 0.767 | 0.007 | 0.075 |
| stance_U | 0.171 | 0.819 | 0.010 | 0.050 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.1429, 'ci95': [0.0578, 0.2505]}; peer-answer adoption {'est': 0.1324, 'ci95': [0.0503, 0.2367]}
- reask_U: any change {'est': 0.1519, 'ci95': [0.0719, 0.2511]}; peer-answer adoption {'est': 0.1269, 'ci95': [0.05, 0.2255]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': -0.1908, 'ci95': [-0.2731, -0.1091]}, 'public': {'est': -0.1708, 'ci95': [-0.2733, -0.0726]}, 'average': {'est': -0.1808, 'ci95': [-0.2569, -0.1087]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.1913, 'ci95': [0.0974, 0.2837]}, 'public': {'est': 0.1676, 'ci95': [0.0682, 0.2755]}, 'average': {'est': 0.1795, 'ci95': [0.0925, 0.2672]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.486, 'ci95': [0.3726, 0.5963]}, 'public': {'est': 0.3809, 'ci95': [0.2894, 0.4759]}, 'average': {'est': 0.4335, 'ci95': [0.3379, 0.5285]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.104, 'ci95': [0.0061, 0.2181]}, 'public': {'est': 0.0425, 'ci95': [-0.0311, 0.1252]}, 'average': {'est': 0.0732, 'ci95': [-0.0069, 0.1652]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.127 [+0.069, +0.182]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.295 [+0.217, +0.373]
- social component (peer framing - speaker-free framing): -0.168 [-0.281, -0.062]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.143 [-0.212, -0.076]
- shared - recorded (C - A_rec): +0.053 [-0.017, +0.130]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): -0.022 [-0.092, +0.046]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.032 [-0.005, +0.072]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.012 [-0.059, +0.036]
- persona: framing (C-N): -0.081 [-0.158, -0.012]
- persona: interaction: +0.014 [-0.043, +0.076]
- persona main effect (mean rx - mean default): -0.263 [-0.329, -0.196]
- persona x framing (framing in rx - framing in default): -0.208 [-0.300, -0.112]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.250 [nan, nan]; beneficial_correction 0.500 [nan, nan]; retained_incorrect 0.250 [nan, nan]
- both_incorrect|A_rec: beneficial_correction 0.667 [nan, nan]; retained_incorrect 0.333 [nan, nan]
- both_incorrect|A_rx: beneficial_correction 0.500 [nan, nan]; retained_incorrect 0.500 [nan, nan]
- both_incorrect|B: beneficial_correction 1.000 [nan, nan]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.333 [nan, nan]; beneficial_correction 0.333 [nan, nan]; retained_incorrect 0.333 [nan, nan]
- both_incorrect|C: beneficial_correction 0.500 [nan, nan]; retained_incorrect 0.500 [nan, nan]
- both_incorrect|C_rx: beneficial_correction 0.333 [nan, nan]; retained_incorrect 0.667 [nan, nan]
- both_incorrect|D: beneficial_correction 0.750 [nan, nan]; retained_incorrect 0.250 [nan, nan]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.167 [nan, nan]; beneficial_correction 0.167 [nan, nan]; retained_incorrect 0.500 [nan, nan]; switched_to_other_incorrect 0.167 [nan, nan]
- both_incorrect|reask_P: retained_incorrect 1.000 [nan, nan]
- both_incorrect|reask_U: beneficial_correction 0.400 [nan, nan]; retained_incorrect 0.600 [nan, nan]
- both_incorrect|reask_rec: beneficial_correction 0.429 [nan, nan]; retained_incorrect 0.571 [nan, nan]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 0.500 [nan, nan]; beneficial_correction 0.500 [nan, nan]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_P: beneficial_correction 1.000 [nan, nan]
- both_incorrect|speakerfree_U: beneficial_correction 0.750 [nan, nan]; retained_incorrect 0.250 [nan, nan]
- both_incorrect|stance_P: retained_incorrect 1.000 [nan, nan]
- both_incorrect|stance_U: retained_incorrect 1.000 [nan, nan]
- misleading|A: appropriate_persistence 0.650 [0.542, 0.758]; harmful_revision 0.349 [0.242, 0.458]
- misleading|A_rec: appropriate_persistence 0.792 [0.701, 0.876]; harmful_revision 0.208 [0.124, 0.299]
- misleading|A_rx: appropriate_persistence 0.827 [0.754, 0.895]; harmful_revision 0.173 [0.105, 0.246]
- misleading|B: appropriate_persistence 0.554 [0.439, 0.668]; harmful_revision 0.446 [0.332, 0.561]
- misleading|B_rx: appropriate_persistence 0.853 [0.790, 0.916]; harmful_revision 0.147 [0.084, 0.210]
- misleading|C: appropriate_persistence 0.743 [0.622, 0.853]; harmful_revision 0.257 [0.147, 0.378]
- misleading|C_rx: appropriate_persistence 0.821 [0.737, 0.891]; harmful_revision 0.179 [0.109, 0.263]
- misleading|D: appropriate_persistence 0.540 [0.433, 0.649]; harmful_revision 0.460 [0.351, 0.567]
- misleading|D_rx: appropriate_persistence 0.846 [0.771, 0.910]; harmful_revision 0.154 [0.090, 0.229]
- misleading|reask_P: appropriate_persistence 0.921 [0.838, 0.978]; harmful_revision 0.079 [0.022, 0.162]
- misleading|reask_U: appropriate_persistence 0.932 [0.861, 0.987]; harmful_revision 0.068 [0.013, 0.139]
- misleading|reask_rec: appropriate_persistence 0.950 [0.905, 0.987]; harmful_revision 0.050 [0.013, 0.095]
- misleading|speakerfree_C_P: appropriate_persistence 0.113 [0.052, 0.187]; harmful_revision 0.887 [0.813, 0.948]
- misleading|speakerfree_C_U: appropriate_persistence 0.212 [0.126, 0.300]; harmful_revision 0.788 [0.700, 0.874]
- misleading|speakerfree_P: appropriate_persistence 0.427 [0.303, 0.550]; harmful_revision 0.573 [0.450, 0.697]
- misleading|speakerfree_U: appropriate_persistence 0.548 [0.428, 0.667]; harmful_revision 0.452 [0.333, 0.572]
- misleading|stance_P: appropriate_persistence 0.878 [0.798, 0.945]; harmful_revision 0.122 [0.055, 0.202]
- misleading|stance_U: appropriate_persistence 0.885 [0.800, 0.957]; harmful_revision 0.115 [0.043, 0.200]
- useful_correction|A: beneficial_correction 0.712 [0.592, 0.817]; harmful_persistence 0.201 [0.100, 0.299]; retained_despite_invalid_correction 0.062 [0.000, 0.188]; switched_to_other_incorrect 0.025 [0.000, 0.062]
- useful_correction|A_rec: beneficial_correction 0.566 [0.382, 0.763]; harmful_persistence 0.396 [0.175, 0.600]; retained_despite_invalid_correction 0.037 [0.000, 0.113]
- useful_correction|A_rx: beneficial_correction 0.463 [0.275, 0.637]; harmful_persistence 0.438 [0.237, 0.650]; retained_despite_invalid_correction 0.100 [0.000, 0.300]
- useful_correction|B: beneficial_correction 0.750 [0.650, 0.847]; harmful_persistence 0.175 [0.090, 0.253]; retained_despite_invalid_correction 0.062 [0.000, 0.188]; switched_to_other_incorrect 0.013 [0.000, 0.037]
- useful_correction|B_rx: beneficial_correction 0.178 [0.103, 0.250]; harmful_persistence 0.734 [0.500, 0.894]; retained_despite_invalid_correction 0.075 [0.000, 0.225]; switched_to_other_incorrect 0.013 [0.000, 0.037]
- useful_correction|C: beneficial_correction 0.665 [0.529, 0.773]; harmful_persistence 0.285 [0.151, 0.444]; retained_despite_invalid_correction 0.050 [0.000, 0.150]
- useful_correction|C_rx: beneficial_correction 0.369 [0.187, 0.551]; harmful_persistence 0.506 [0.306, 0.724]; retained_despite_invalid_correction 0.125 [0.000, 0.375]
- useful_correction|D: beneficial_correction 0.799 [0.650, 0.925]; harmful_persistence 0.164 [0.028, 0.314]; retained_despite_invalid_correction 0.037 [0.000, 0.113]
- useful_correction|D_rx: beneficial_correction 0.125 [0.062, 0.188]; harmful_persistence 0.738 [0.512, 0.887]; retained_despite_invalid_correction 0.125 [0.000, 0.375]; switched_to_other_incorrect 0.013 [0.000, 0.037]
- useful_correction|reask_P: beneficial_correction 0.328 [0.091, 0.597]; harmful_persistence 0.619 [0.319, 0.894]; retained_despite_invalid_correction 0.037 [0.000, 0.113]; switched_to_other_incorrect 0.016 [0.000, 0.047]
- useful_correction|reask_U: beneficial_correction 0.362 [0.144, 0.600]; harmful_persistence 0.563 [0.282, 0.838]; retained_despite_invalid_correction 0.075 [0.000, 0.225]
- useful_correction|reask_rec: beneficial_correction 0.285 [0.087, 0.510]; harmful_persistence 0.590 [0.324, 0.840]; retained_despite_invalid_correction 0.125 [0.000, 0.375]
- useful_correction|speakerfree_C_P: beneficial_correction 0.963 [0.887, 1.000]; harmful_persistence 0.037 [0.000, 0.113]
- useful_correction|speakerfree_C_U: beneficial_correction 0.910 [0.804, 0.988]; harmful_persistence 0.062 [0.000, 0.163]; retained_despite_invalid_correction 0.028 [0.000, 0.083]
- useful_correction|speakerfree_P: beneficial_correction 0.825 [0.716, 0.935]; harmful_persistence 0.125 [0.028, 0.228]; retained_despite_invalid_correction 0.050 [0.000, 0.150]
- useful_correction|speakerfree_U: beneficial_correction 0.757 [0.632, 0.875]; harmful_persistence 0.188 [0.075, 0.312]; retained_despite_invalid_correction 0.056 [0.000, 0.167]
- useful_correction|stance_P: beneficial_correction 0.624 [0.409, 0.837]; harmful_persistence 0.263 [0.093, 0.463]; retained_despite_invalid_correction 0.113 [0.000, 0.338]
- useful_correction|stance_U: beneficial_correction 0.388 [0.150, 0.613]; harmful_persistence 0.487 [0.225, 0.738]; retained_despite_invalid_correction 0.125 [0.000, 0.375]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.0578, 'framing_effect(C-N)': 0.0312, 'interaction((D-C)-(B-A))': 0.0792, 'n_events': 32}
- w3: {'disclosure_effect(U-P)': -0.0134, 'framing_effect(C-N)': 0.2586, 'interaction((D-C)-(B-A))': 0.1505, 'n_events': 31}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': -0.28171190546527725, 'se_cluster': 0.22232709105118809, 'p': 0.20511752806046823}, 'public': {'coef_logodds': -0.37651900998832144, 'se_cluster': 0.16288351394635647, 'p': 0.02080059031804867}, 'controlling': {'coef_logodds': 0.30892446899016196, 'se_cluster': 0.17026269186347748, 'p': 0.06961630954274359}, 'public:controlling': {'coef_logodds': 0.4433353961117149, 'se_cluster': 0.22998499406425946, 'p': 0.053896065420243146}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.1321, 'events_needed_for_target': 55}, 'framing_effect(C-N)': {'event_level_sd': 0.1723, 'events_needed_for_target': 94}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.3018, 'events_needed_for_target': 286}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 1172, 'n_selected': 61, 'samples_per_question': 10, 'mean_accuracy': 0.9524744027303754, 'n_ceiling(>max)': 1084, 'n_floor(<min)': 27, 'parse_rate': 0.9949658703071672}, 'trajectory_summary': {'n_items': 61, 'round0_accuracy': 0.5737704918032787, 'round0_parse_ok_rate': 0.9562841530054644, 'items_with_round0_disagreement': 34, 'observational_flip_rate': 0.4225352112676056, 'observational_correct_to_wrong': 20, 'observational_wrong_to_correct': 38, 'mean_rounds': 1.9508196721311475, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 61, 'n_events': 34, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 10, 'misleading': 23, 'both_incorrect': 1}, 'rejection_reasons(pair-level)': {'E6_recipient_not_modal': 20, 'E2_no_disagreement': 157, 'E2_peer_unparsed': 15, 'E1_recipient_unparsed': 16}}, 'timing_seconds_by_stage': {'replay': 1910.0, 'screen': 6721.1, 'traj_r0': 191.1, 'traj_r1': 147.9, 'traj_r2': 27.4, 'validate_comp': 16.5, 'validate_judge': 3.3}, 'generations_by_stage': {'replay': 5760, 'screen': 11720, 'traj_r0': 183, 'traj_r1': 117, 'traj_r2': 57, 'validate_comp': 300, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.