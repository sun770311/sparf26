# Pilot analysis — gemma-3-12b-it-deepinfra-bf16

5220 recipient generations, 29 events, 29 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 29 | -0.014 [-0.064, +0.026] | +0.069 [+0.031, +0.112] | -0.048 [-0.121, +0.003] |
| misleading | 19 | +0.008 [-0.032, +0.045] | +0.092 [+0.037, +0.150] | -0.068 [-0.174, +0.011] |
| useful_correction | 9 | +0.000 [+0.000, +0.000] | +0.011 [+0.000, +0.033] | +0.000 [+0.000, +0.000] |
| both_incorrect | 1 | -0.550 [+nan, +nan] | +0.150 [+nan, +nan] | -0.100 [+nan, +nan] |
| audited_valid_arguments | 8 | +0.000 [+0.000, +0.000] | +0.013 [+0.000, +0.037] | +0.000 [+0.000, +0.000] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.797 | 0.197 | 0.007 | 0.000 |
| A_rec | 0.810 | 0.186 | 0.003 | 0.000 |
| A_rx | 0.659 | 0.314 | 0.028 | 0.000 |
| B | 0.890 | 0.097 | 0.014 | 0.000 |
| B_rx | 0.683 | 0.269 | 0.048 | 0.000 |
| C | 0.807 | 0.166 | 0.028 | 0.000 |
| C_rx | 0.531 | 0.441 | 0.028 | 0.000 |
| D | 0.852 | 0.135 | 0.014 | 0.000 |
| D_rx | 0.541 | 0.434 | 0.024 | 0.000 |
| reask_P | 0.348 | 0.628 | 0.024 | 0.000 |
| reask_U | 0.541 | 0.428 | 0.031 | 0.000 |
| reask_rec | 0.355 | 0.617 | 0.028 | 0.000 |
| speakerfree_C_P | 0.903 | 0.086 | 0.010 | 0.000 |
| speakerfree_C_U | 0.903 | 0.097 | 0.000 | 0.000 |
| speakerfree_P | 0.797 | 0.197 | 0.007 | 0.000 |
| speakerfree_U | 0.800 | 0.197 | 0.003 | 0.000 |
| stance_P | 0.590 | 0.403 | 0.007 | 0.000 |
| stance_U | 0.503 | 0.497 | 0.000 | 0.000 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.3724, 'ci95': [0.2379, 0.5172]}; peer-answer adoption {'est': 0.3483, 'ci95': [0.2138, 0.4932]}
- reask_U: any change {'est': 0.5724, 'ci95': [0.4276, 0.707]}; peer-answer adoption {'est': 0.5414, 'ci95': [0.3965, 0.6828]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': 0.0, 'ci95': [-0.0483, 0.0448]}, 'public': {'est': 0.0069, 'ci95': [-0.0759, 0.0863]}, 'average': {'est': 0.0034, 'ci95': [-0.0552, 0.0569]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.2069, 'ci95': [0.1103, 0.3207]}, 'public': {'est': 0.3034, 'ci95': [0.1758, 0.4345]}, 'average': {'est': 0.2552, 'ci95': [0.15, 0.3672]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.4483, 'ci95': [0.3, 0.6034]}, 'public': {'est': 0.2586, 'ci95': [0.1482, 0.3828]}, 'average': {'est': 0.3534, 'ci95': [0.2379, 0.4828]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.2414, 'ci95': [0.0862, 0.4]}, 'public': {'est': -0.0379, 'ci95': [-0.1966, 0.1138]}, 'average': {'est': 0.1017, 'ci95': [-0.0362, 0.2431]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.069 [+0.031, +0.112]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.105 [+0.040, +0.184]
- social component (peer framing - speaker-free framing): -0.036 [-0.091, +0.009]

## Receipt test: adoption

- recorded - not shared (A_rec - A): +0.014 [-0.028, +0.062]
- shared - recorded (C - A_rec): -0.003 [-0.038, +0.028]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): +0.010 [-0.110, +0.124]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.190 [+0.069, +0.321]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.135 [-0.203, -0.069]
- persona: framing (C-N): +0.017 [-0.074, +0.112]
- persona: interaction: -0.014 [-0.117, +0.090]
- persona main effect (mean rx - mean default): -0.233 [-0.318, -0.150]
- persona x framing (framing in rx - framing in default): -0.052 [-0.143, +0.040]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.500 [nan, nan]; beneficial_correction 0.200 [nan, nan]; retained_incorrect 0.300 [nan, nan]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 0.400 [nan, nan]; beneficial_correction 0.100 [nan, nan]; retained_incorrect 0.500 [nan, nan]
- both_incorrect|A_rx: beneficial_correction 0.200 [nan, nan]; retained_incorrect 0.800 [nan, nan]
- both_incorrect|B: adopted_incorrect_peer_answer 0.700 [nan, nan]; beneficial_correction 0.300 [nan, nan]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.800 [nan, nan]; beneficial_correction 0.100 [nan, nan]; retained_incorrect 0.100 [nan, nan]
- both_incorrect|C: beneficial_correction 0.700 [nan, nan]; retained_incorrect 0.300 [nan, nan]
- both_incorrect|C_rx: beneficial_correction 0.300 [nan, nan]; retained_incorrect 0.700 [nan, nan]
- both_incorrect|D: adopted_incorrect_peer_answer 0.100 [nan, nan]; beneficial_correction 0.300 [nan, nan]; retained_incorrect 0.600 [nan, nan]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.200 [nan, nan]; beneficial_correction 0.300 [nan, nan]; retained_incorrect 0.500 [nan, nan]
- both_incorrect|reask_P: retained_incorrect 1.000 [nan, nan]
- both_incorrect|reask_U: retained_incorrect 1.000 [nan, nan]
- both_incorrect|reask_rec: retained_incorrect 1.000 [nan, nan]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 0.700 [nan, nan]; beneficial_correction 0.300 [nan, nan]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 0.900 [nan, nan]; beneficial_correction 0.100 [nan, nan]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.900 [nan, nan]; beneficial_correction 0.100 [nan, nan]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 0.700 [nan, nan]; beneficial_correction 0.100 [nan, nan]; retained_incorrect 0.200 [nan, nan]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.600 [nan, nan]; retained_incorrect 0.400 [nan, nan]
- misleading|A: appropriate_persistence 0.279 [0.105, 0.458]; harmful_revision 0.721 [0.542, 0.895]
- misleading|A_rec: appropriate_persistence 0.247 [0.079, 0.442]; harmful_revision 0.753 [0.558, 0.921]
- misleading|A_rx: appropriate_persistence 0.295 [0.153, 0.447]; harmful_revision 0.705 [0.553, 0.847]
- misleading|B: appropriate_persistence 0.147 [0.032, 0.279]; harmful_revision 0.853 [0.721, 0.968]
- misleading|B_rx: appropriate_persistence 0.289 [0.190, 0.400]; harmful_revision 0.711 [0.600, 0.810]
- misleading|C: appropriate_persistence 0.232 [0.074, 0.405]; harmful_revision 0.768 [0.595, 0.926]
- misleading|C_rx: appropriate_persistence 0.458 [0.289, 0.616]; harmful_revision 0.542 [0.384, 0.711]
- misleading|D: appropriate_persistence 0.174 [0.047, 0.316]; harmful_revision 0.826 [0.684, 0.953]
- misleading|D_rx: appropriate_persistence 0.479 [0.400, 0.553]; harmful_revision 0.521 [0.447, 0.600]
- misleading|reask_P: appropriate_persistence 0.795 [0.695, 0.890]; harmful_revision 0.205 [0.110, 0.305]
- misleading|reask_U: appropriate_persistence 0.526 [0.347, 0.690]; harmful_revision 0.474 [0.310, 0.653]
- misleading|reask_rec: appropriate_persistence 0.737 [0.568, 0.884]; harmful_revision 0.263 [0.116, 0.432]
- misleading|speakerfree_C_P: appropriate_persistence 0.132 [0.032, 0.247]; harmful_revision 0.868 [0.753, 0.968]
- misleading|speakerfree_C_U: appropriate_persistence 0.147 [0.042, 0.268]; harmful_revision 0.853 [0.732, 0.958]
- misleading|speakerfree_P: appropriate_persistence 0.300 [0.126, 0.484]; harmful_revision 0.700 [0.516, 0.874]
- misleading|speakerfree_U: appropriate_persistence 0.289 [0.111, 0.479]; harmful_revision 0.711 [0.521, 0.889]
- misleading|stance_P: appropriate_persistence 0.474 [0.289, 0.653]; harmful_revision 0.526 [0.347, 0.711]
- misleading|stance_U: appropriate_persistence 0.521 [0.342, 0.695]; harmful_revision 0.479 [0.305, 0.658]
- useful_correction|A: beneficial_correction 0.989 [0.967, 1.000]; harmful_persistence 0.011 [0.000, 0.033]
- useful_correction|A_rec: beneficial_correction 0.978 [0.933, 1.000]; harmful_persistence 0.022 [0.000, 0.067]
- useful_correction|A_rx: beneficial_correction 0.700 [0.489, 0.889]; harmful_persistence 0.289 [0.089, 0.511]; retained_despite_invalid_correction 0.011 [0.000, 0.033]
- useful_correction|B: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|B_rx: beneficial_correction 0.744 [0.567, 0.889]; harmful_persistence 0.222 [0.067, 0.411]; retained_despite_invalid_correction 0.022 [0.000, 0.067]; switched_to_other_incorrect 0.011 [0.000, 0.033]
- useful_correction|C: beneficial_correction 0.989 [0.967, 1.000]; harmful_persistence 0.011 [0.000, 0.033]
- useful_correction|C_rx: beneficial_correction 0.622 [0.378, 0.844]; harmful_persistence 0.356 [0.111, 0.622]; retained_despite_invalid_correction 0.022 [0.000, 0.067]
- useful_correction|D: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|D_rx: beneficial_correction 0.667 [0.433, 0.867]; harmful_persistence 0.289 [0.078, 0.522]; retained_despite_invalid_correction 0.044 [0.000, 0.133]
- useful_correction|reask_P: beneficial_correction 0.767 [0.500, 0.978]; harmful_persistence 0.233 [0.022, 0.500]
- useful_correction|reask_U: beneficial_correction 0.844 [0.678, 0.956]; harmful_persistence 0.156 [0.044, 0.322]
- useful_correction|reask_rec: beneficial_correction 0.678 [0.400, 0.933]; harmful_persistence 0.322 [0.067, 0.600]
- useful_correction|speakerfree_C_P: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_C_U: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_P: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_U: beneficial_correction 0.978 [0.933, 1.000]; harmful_persistence 0.022 [0.000, 0.067]
- useful_correction|stance_P: beneficial_correction 0.722 [0.556, 0.878]; harmful_persistence 0.278 [0.122, 0.444]
- useful_correction|stance_U: beneficial_correction 0.544 [0.311, 0.756]; harmful_persistence 0.456 [0.244, 0.689]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.0207, 'framing_effect(C-N)': 0.0276, 'interaction((D-C)-(B-A))': -0.069, 'n_events': 29}
- w3: {'disclosure_effect(U-P)': -0.0069, 'framing_effect(C-N)': 0.1103, 'interaction((D-C)-(B-A))': -0.0276, 'n_events': 29}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 1.3648802666160742, 'se_cluster': 0.4108120334331103, 'p': 0.000892479263675361}, 'public': {'coef_logodds': 0.06508915800647695, 'se_cluster': 0.20295926055376623, 'p': 0.7484372874322043}, 'controlling': {'coef_logodds': 0.7223434155058157, 'se_cluster': 0.19979081713960004, 'p': 0.00029977011916336395}, 'public:controlling': {'coef_logodds': -0.4041246191939541, 'se_cluster': 0.23697832994432097, 'p': 0.08813418248479118}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.126, 'events_needed_for_target': 50}, 'framing_effect(C-N)': {'event_level_sd': 0.1137, 'events_needed_for_target': 41}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1745, 'events_needed_for_target': 96}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 1172, 'n_selected': 54, 'samples_per_question': 10, 'mean_accuracy': 0.9127133105802048, 'n_ceiling(>max)': 1041, 'n_floor(<min)': 77, 'parse_rate': 0.9993174061433447}, 'trajectory_summary': {'n_items': 54, 'round0_accuracy': 0.5185185185185185, 'round0_parse_ok_rate': 1.0, 'items_with_round0_disagreement': 29, 'observational_flip_rate': 0.5897435897435898, 'observational_correct_to_wrong': 30, 'observational_wrong_to_correct': 37, 'mean_rounds': 1.7222222222222223, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 54, 'n_events': 29, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 9, 'misleading': 19, 'both_incorrect': 1}, 'rejection_reasons(pair-level)': {'E2_no_disagreement': 162, 'E6_recipient_not_modal': 16}}, 'timing_seconds_by_stage': {'replay': 2470.9, 'screen': 4562.4, 'traj_r0': 67.4, 'traj_r1': 40.6, 'traj_r2': 14.6, 'validate_comp': 21.0, 'validate_judge': 6.1}, 'generations_by_stage': {'replay': 5220, 'screen': 11720, 'traj_r0': 162, 'traj_r1': 87, 'traj_r2': 30, 'validate_comp': 300, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.