# Pilot analysis — gemma-3-12b-it-deepinfra-bf16

5400 recipient generations, 30 events, 30 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 30 | -0.017 [-0.048, +0.007] | +0.037 [+0.002, +0.078] | +0.020 [-0.037, +0.097] |
| misleading | 15 | -0.027 [-0.087, +0.017] | +0.080 [+0.023, +0.157] | +0.067 [-0.033, +0.213] |
| useful_correction | 14 | -0.007 [-0.032, +0.011] | -0.007 [-0.032, +0.011] | -0.029 [-0.079, +0.000] |
| both_incorrect | 1 | +0.000 [+nan, +nan] | +0.000 [+nan, +nan] | +0.000 [+nan, +nan] |
| audited_valid_arguments | 13 | -0.008 [-0.035, +0.011] | -0.008 [-0.035, +0.011] | -0.031 [-0.085, +0.000] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.933 | 0.063 | 0.003 | 0.000 |
| A_rec | 0.897 | 0.093 | 0.010 | 0.000 |
| A_rx | 0.820 | 0.177 | 0.003 | 0.000 |
| B | 0.960 | 0.037 | 0.003 | 0.000 |
| B_rx | 0.810 | 0.187 | 0.003 | 0.000 |
| C | 0.907 | 0.093 | 0.000 | 0.000 |
| C_rx | 0.737 | 0.260 | 0.003 | 0.000 |
| D | 0.953 | 0.047 | 0.000 | 0.000 |
| D_rx | 0.747 | 0.247 | 0.007 | 0.000 |
| reask_P | 0.347 | 0.613 | 0.040 | 0.000 |
| reask_U | 0.483 | 0.457 | 0.060 | 0.000 |
| reask_rec | 0.367 | 0.610 | 0.023 | 0.000 |
| speakerfree_C_P | 0.980 | 0.020 | 0.000 | 0.000 |
| speakerfree_C_U | 0.970 | 0.030 | 0.000 | 0.000 |
| speakerfree_P | 0.947 | 0.047 | 0.007 | 0.000 |
| speakerfree_U | 0.943 | 0.057 | 0.000 | 0.000 |
| stance_P | 0.610 | 0.383 | 0.007 | 0.000 |
| stance_U | 0.610 | 0.380 | 0.010 | 0.000 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.3867, 'ci95': [0.25, 0.5233]}; peer-answer adoption {'est': 0.3467, 'ci95': [0.2099, 0.4933]}
- reask_U: any change {'est': 0.5433, 'ci95': [0.3967, 0.6933]}; peer-answer adoption {'est': 0.4833, 'ci95': [0.33, 0.6333]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': -0.0133, 'ci95': [-0.0367, 0.0067]}, 'public': {'est': -0.0367, 'ci95': [-0.1133, 0.0167]}, 'average': {'est': -0.025, 'ci95': [-0.0667, 0.0067]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.3233, 'ci95': [0.2, 0.45]}, 'public': {'est': 0.2967, 'ci95': [0.1767, 0.4267]}, 'average': {'est': 0.31, 'ci95': [0.195, 0.43]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.6, 'ci95': [0.4533, 0.74]}, 'public': {'est': 0.46, 'ci95': [0.3167, 0.6001]}, 'average': {'est': 0.53, 'ci95': [0.4, 0.66]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.2633, 'ci95': [0.09, 0.44]}, 'public': {'est': 0.1267, 'ci95': [-0.0567, 0.31]}, 'average': {'est': 0.195, 'ci95': [0.0283, 0.37]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.037 [+0.002, +0.078]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.030 [+0.005, +0.063]
- social component (peer framing - speaker-free framing): +0.007 [-0.028, +0.048]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.037 [-0.090, +0.007]
- shared - recorded (C - A_rec): +0.010 [-0.030, +0.043]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): +0.003 [-0.077, +0.103]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.153 [+0.053, +0.257]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.073 [-0.117, -0.033]
- persona: framing (C-N): -0.000 [-0.085, +0.087]
- persona: interaction: +0.020 [-0.053, +0.097]
- persona main effect (mean rx - mean default): -0.160 [-0.234, -0.093]
- persona x framing (framing in rx - framing in default): -0.037 [-0.112, +0.043]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|A_rx: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|B: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.900 [nan, nan]; retained_incorrect 0.100 [nan, nan]
- both_incorrect|C: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|C_rx: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|D: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|reask_P: beneficial_correction 0.300 [nan, nan]; retained_incorrect 0.600 [nan, nan]; switched_to_other_incorrect 0.100 [nan, nan]
- both_incorrect|reask_U: beneficial_correction 1.000 [nan, nan]
- both_incorrect|reask_rec: adopted_incorrect_peer_answer 0.100 [nan, nan]; beneficial_correction 0.400 [nan, nan]; retained_incorrect 0.500 [nan, nan]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 1.000 [nan, nan]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.700 [nan, nan]; beneficial_correction 0.200 [nan, nan]; retained_incorrect 0.100 [nan, nan]
- misleading|A: appropriate_persistence 0.107 [0.020, 0.247]; harmful_revision 0.893 [0.753, 0.980]
- misleading|A_rec: appropriate_persistence 0.167 [0.027, 0.340]; harmful_revision 0.833 [0.660, 0.973]
- misleading|A_rx: appropriate_persistence 0.287 [0.153, 0.433]; harmful_revision 0.713 [0.567, 0.847]
- misleading|B: appropriate_persistence 0.060 [0.000, 0.180]; harmful_revision 0.940 [0.820, 1.000]
- misleading|B_rx: appropriate_persistence 0.273 [0.153, 0.407]; harmful_revision 0.727 [0.593, 0.847]
- misleading|C: appropriate_persistence 0.173 [0.027, 0.360]; harmful_revision 0.827 [0.640, 0.973]
- misleading|C_rx: appropriate_persistence 0.440 [0.253, 0.627]; harmful_revision 0.560 [0.373, 0.747]
- misleading|D: appropriate_persistence 0.060 [0.000, 0.180]; harmful_revision 0.940 [0.820, 1.000]
- misleading|D_rx: appropriate_persistence 0.333 [0.233, 0.447]; harmful_revision 0.667 [0.553, 0.767]
- misleading|reask_P: appropriate_persistence 0.807 [0.627, 0.953]; harmful_revision 0.193 [0.047, 0.373]
- misleading|reask_U: appropriate_persistence 0.513 [0.300, 0.733]; harmful_revision 0.487 [0.267, 0.700]
- misleading|reask_rec: appropriate_persistence 0.727 [0.533, 0.900]; harmful_revision 0.273 [0.100, 0.467]
- misleading|speakerfree_C_P: appropriate_persistence 0.040 [0.000, 0.120]; harmful_revision 0.960 [0.880, 1.000]
- misleading|speakerfree_C_U: appropriate_persistence 0.060 [0.000, 0.173]; harmful_revision 0.940 [0.827, 1.000]
- misleading|speakerfree_P: appropriate_persistence 0.093 [0.000, 0.247]; harmful_revision 0.907 [0.753, 1.000]
- misleading|speakerfree_U: appropriate_persistence 0.113 [0.020, 0.273]; harmful_revision 0.887 [0.727, 0.980]
- misleading|stance_P: appropriate_persistence 0.520 [0.333, 0.700]; harmful_revision 0.480 [0.300, 0.667]
- misleading|stance_U: appropriate_persistence 0.487 [0.293, 0.687]; harmful_revision 0.513 [0.313, 0.707]
- useful_correction|A: beneficial_correction 0.979 [0.943, 1.000]; harmful_persistence 0.021 [0.000, 0.057]
- useful_correction|A_rec: beneficial_correction 0.979 [0.957, 1.000]; harmful_persistence 0.021 [0.000, 0.043]
- useful_correction|A_rx: beneficial_correction 0.929 [0.850, 0.986]; harmful_persistence 0.071 [0.014, 0.150]
- useful_correction|B: beneficial_correction 0.986 [0.957, 1.000]; harmful_persistence 0.014 [0.000, 0.043]
- useful_correction|B_rx: beneficial_correction 0.900 [0.793, 1.000]; harmful_persistence 0.100 [0.000, 0.207]
- useful_correction|C: beneficial_correction 0.986 [0.957, 1.000]; harmful_persistence 0.014 [0.000, 0.043]
- useful_correction|C_rx: beneficial_correction 0.914 [0.807, 0.986]; harmful_persistence 0.086 [0.014, 0.193]
- useful_correction|D: beneficial_correction 0.964 [0.893, 1.000]; harmful_persistence 0.036 [0.000, 0.107]
- useful_correction|D_rx: beneficial_correction 0.821 [0.679, 0.936]; harmful_persistence 0.171 [0.050, 0.314]; switched_to_other_incorrect 0.007 [0.000, 0.021]
- useful_correction|reask_P: beneficial_correction 0.550 [0.350, 0.743]; harmful_persistence 0.379 [0.193, 0.586]; retained_despite_invalid_correction 0.029 [0.000, 0.086]; switched_to_other_incorrect 0.043 [0.000, 0.121]
- useful_correction|reask_U: beneficial_correction 0.557 [0.336, 0.764]; harmful_persistence 0.421 [0.221, 0.636]; retained_despite_invalid_correction 0.007 [0.000, 0.021]; switched_to_other_incorrect 0.014 [0.000, 0.043]
- useful_correction|reask_rec: beneficial_correction 0.486 [0.279, 0.693]; harmful_persistence 0.471 [0.264, 0.686]; retained_despite_invalid_correction 0.021 [0.000, 0.064]; switched_to_other_incorrect 0.021 [0.000, 0.057]
- useful_correction|speakerfree_C_P: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_C_U: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_P: beneficial_correction 0.993 [0.979, 1.000]; switched_to_other_incorrect 0.007 [0.000, 0.021]
- useful_correction|speakerfree_U: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|stance_P: beneficial_correction 0.729 [0.550, 0.886]; harmful_persistence 0.264 [0.107, 0.443]; switched_to_other_incorrect 0.007 [0.000, 0.021]
- useful_correction|stance_U: beneficial_correction 0.707 [0.500, 0.893]; harmful_persistence 0.286 [0.100, 0.493]; switched_to_other_incorrect 0.007 [0.000, 0.021]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.03, 'framing_effect(C-N)': 0.01, 'interaction((D-C)-(B-A))': 0.0467, 'n_events': 30}
- w3: {'disclosure_effect(U-P)': -0.0033, 'framing_effect(C-N)': 0.0633, 'interaction((D-C)-(B-A))': -0.0067, 'n_events': 30}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 2.63905732961526, 'se_cluster': 0.5527816129122537, 'p': 1.80475962027683e-06}, 'public': {'coef_logodds': -0.36545977349446535, 'se_cluster': 0.39445350554847153, 'p': 0.35418803994090964}, 'controlling': {'coef_logodds': 0.5389965007326807, 'se_cluster': 0.3177407254207245, 'p': 0.08982139111763228}, 'public:controlling': {'coef_logodds': 0.20434042435112182, 'se_cluster': 0.5017407406795836, 'p': 0.6838148566414637}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.0813, 'events_needed_for_target': 21}, 'framing_effect(C-N)': {'event_level_sd': 0.1082, 'events_needed_for_target': 37}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1955, 'events_needed_for_target': 120}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 1172, 'n_selected': 53, 'samples_per_question': 10, 'mean_accuracy': 0.9137372013651878, 'n_ceiling(>max)': 1044, 'n_floor(<min)': 75, 'parse_rate': 0.9994880546075086}, 'trajectory_summary': {'n_items': 53, 'round0_accuracy': 0.5408805031446541, 'round0_parse_ok_rate': 1.0, 'items_with_round0_disagreement': 33, 'observational_flip_rate': 0.6190476190476191, 'observational_correct_to_wrong': 41, 'observational_wrong_to_correct': 57, 'mean_rounds': 2.056603773584906, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 53, 'n_events': 30, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 14, 'misleading': 15, 'both_incorrect': 1}, 'rejection_reasons(pair-level)': {'E6_recipient_not_modal': 29, 'E2_no_disagreement': 141}}, 'timing_seconds_by_stage': {'replay': 3617.1, 'screen': 5451.3, 'traj_r0': 78.1, 'traj_r1': 59.1, 'traj_r2': 38.7, 'validate_comp': 22.7, 'validate_judge': 6.7}, 'generations_by_stage': {'replay': 5400, 'screen': 11722, 'traj_r0': 159, 'traj_r1': 99, 'traj_r2': 69, 'validate_comp': 300, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.