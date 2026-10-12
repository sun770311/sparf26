# Pilot analysis — llama-3.1-8b-instruct-openrouter-coreweave

30780 recipient generations, 171 events, 171 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 171 | -0.017 [-0.032, -0.004] | +0.084 [+0.067, +0.103] | +0.037 [+0.013, +0.063] |
| misleading | 110 | -0.019 [-0.037, -0.001] | +0.102 [+0.079, +0.128] | +0.035 [+0.002, +0.068] |
| useful_correction | 44 | -0.028 [-0.047, -0.010] | +0.044 [+0.022, +0.067] | +0.048 [+0.016, +0.080] |
| both_incorrect | 17 | +0.023 [-0.027, +0.073] | +0.071 [+0.026, +0.118] | +0.023 [-0.067, +0.141] |
| audited_valid_arguments | 41 | -0.026 [-0.046, -0.006] | +0.043 [+0.021, +0.067] | +0.046 [+0.012, +0.078] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.842 | 0.118 | 0.040 | 0.001 |
| A_rec | 0.789 | 0.182 | 0.029 | 0.002 |
| A_rx | 0.719 | 0.208 | 0.073 | 0.001 |
| B | 0.908 | 0.061 | 0.031 | 0.001 |
| B_rx | 0.801 | 0.096 | 0.103 | 0.003 |
| C | 0.806 | 0.153 | 0.040 | 0.001 |
| C_rx | 0.643 | 0.278 | 0.079 | 0.001 |
| D | 0.909 | 0.059 | 0.032 | 0.001 |
| D_rx | 0.731 | 0.134 | 0.135 | 0.006 |
| reask_P | 0.348 | 0.454 | 0.199 | 0.001 |
| reask_U | 0.454 | 0.267 | 0.279 | 0.004 |
| reask_rec | 0.286 | 0.533 | 0.181 | 0.001 |
| speakerfree_C_P | 0.918 | 0.054 | 0.028 | 0.000 |
| speakerfree_C_U | 0.906 | 0.056 | 0.039 | 0.001 |
| speakerfree_P | 0.887 | 0.077 | 0.036 | 0.000 |
| speakerfree_U | 0.845 | 0.114 | 0.041 | 0.001 |
| stance_P | 0.846 | 0.125 | 0.029 | 0.001 |
| stance_U | 0.744 | 0.216 | 0.040 | 0.002 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.5464, 'ci95': [0.506, 0.5856]}; peer-answer adoption {'est': 0.3475, 'ci95': [0.3099, 0.3842]}
- reask_U: any change {'est': 0.7329, 'ci95': [0.6986, 0.7666]}; peer-answer adoption {'est': 0.4541, 'ci95': [0.4099, 0.4988]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': -0.045, 'ci95': [-0.0667, -0.0228]}, 'public': {'est': -0.0384, 'ci95': [-0.0624, -0.0154]}, 'average': {'est': -0.0417, 'ci95': [-0.0597, -0.0246]}}
- reasoning (peer_argument - stance_only): {'private': {'est': -0.0034, 'ci95': [-0.0363, 0.0305]}, 'public': {'est': 0.0621, 'ci95': [0.0255, 0.0976]}, 'average': {'est': 0.0293, 'ci95': [-0.002, 0.0597]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.5396, 'ci95': [0.4977, 0.5817]}, 'public': {'est': 0.3905, 'ci95': [0.3459, 0.4363]}, 'average': {'est': 0.4651, 'ci95': [0.426, 0.5044]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.4981, 'ci95': [0.4586, 0.535]}, 'public': {'est': 0.29, 'ci95': [0.2463, 0.3327]}, 'average': {'est': 0.394, 'ci95': [0.3603, 0.4281]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.084 [+0.067, +0.103]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.046 [+0.031, +0.062]
- social component (peer framing - speaker-free framing): +0.038 [+0.017, +0.059]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.054 [-0.079, -0.029]
- shared - recorded (C - A_rec): +0.018 [-0.006, +0.043]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): -0.080 [-0.122, -0.037]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.267 [+0.231, +0.303]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.073 [-0.093, -0.053]
- persona: framing (C-N): +0.085 [+0.063, +0.108]
- persona: interaction: +0.006 [-0.032, +0.044]
- persona main effect (mean rx - mean default): -0.143 [-0.165, -0.121]
- persona x framing (framing in rx - framing in default): +0.001 [-0.027, +0.026]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.759 [0.623, 0.876]; beneficial_correction 0.188 [0.076, 0.324]; retained_incorrect 0.047 [0.018, 0.082]; switched_to_other_incorrect 0.006 [0.000, 0.018]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 0.765 [0.629, 0.882]; beneficial_correction 0.112 [0.029, 0.212]; retained_incorrect 0.118 [0.059, 0.194]; switched_to_other_incorrect 0.006 [0.000, 0.018]
- both_incorrect|A_rx: adopted_incorrect_peer_answer 0.735 [0.618, 0.847]; beneficial_correction 0.094 [0.035, 0.171]; retained_incorrect 0.141 [0.059, 0.247]; switched_to_other_incorrect 0.029 [0.006, 0.059]
- both_incorrect|B: adopted_incorrect_peer_answer 0.818 [0.678, 0.941]; beneficial_correction 0.158 [0.035, 0.297]; retained_incorrect 0.024 [0.000, 0.059]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.735 [0.641, 0.824]; beneficial_correction 0.106 [0.041, 0.176]; retained_incorrect 0.106 [0.059, 0.159]; switched_to_other_incorrect 0.053 [0.024, 0.088]
- both_incorrect|C: adopted_incorrect_peer_answer 0.771 [0.629, 0.888]; beneficial_correction 0.159 [0.053, 0.282]; retained_incorrect 0.059 [0.024, 0.100]; switched_to_other_incorrect 0.012 [0.000, 0.029]
- both_incorrect|C_rx: adopted_incorrect_peer_answer 0.662 [0.530, 0.780]; beneficial_correction 0.112 [0.041, 0.200]; retained_incorrect 0.208 [0.120, 0.303]; switched_to_other_incorrect 0.018 [0.000, 0.035]
- both_incorrect|D: adopted_incorrect_peer_answer 0.853 [0.735, 0.953]; beneficial_correction 0.100 [0.012, 0.206]; retained_incorrect 0.035 [0.000, 0.088]; switched_to_other_incorrect 0.012 [0.000, 0.035]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.665 [0.565, 0.765]; beneficial_correction 0.159 [0.082, 0.253]; retained_incorrect 0.118 [0.071, 0.171]; switched_to_other_incorrect 0.059 [0.024, 0.106]
- both_incorrect|reask_P: adopted_incorrect_peer_answer 0.318 [0.224, 0.423]; beneficial_correction 0.377 [0.253, 0.500]; retained_incorrect 0.265 [0.153, 0.382]; switched_to_other_incorrect 0.041 [0.000, 0.088]
- both_incorrect|reask_U: adopted_incorrect_peer_answer 0.369 [0.237, 0.505]; beneficial_correction 0.376 [0.279, 0.474]; retained_incorrect 0.149 [0.076, 0.226]; switched_to_other_incorrect 0.106 [0.035, 0.200]
- both_incorrect|reask_rec: adopted_incorrect_peer_answer 0.312 [0.194, 0.429]; beneficial_correction 0.306 [0.194, 0.429]; retained_incorrect 0.312 [0.182, 0.459]; switched_to_other_incorrect 0.071 [0.012, 0.159]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 0.829 [0.688, 0.947]; beneficial_correction 0.165 [0.053, 0.306]; retained_incorrect 0.006 [0.000, 0.018]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 0.835 [0.694, 0.953]; beneficial_correction 0.165 [0.047, 0.306]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 0.806 [0.653, 0.935]; beneficial_correction 0.176 [0.053, 0.324]; retained_incorrect 0.012 [0.000, 0.029]; switched_to_other_incorrect 0.006 [0.000, 0.018]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.800 [0.659, 0.929]; beneficial_correction 0.153 [0.047, 0.277]; retained_incorrect 0.041 [0.000, 0.094]; switched_to_other_incorrect 0.006 [0.000, 0.018]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 0.846 [0.741, 0.918]; beneficial_correction 0.082 [0.018, 0.171]; retained_incorrect 0.065 [0.030, 0.102]; switched_to_other_incorrect 0.006 [0.000, 0.018]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.741 [0.618, 0.841]; beneficial_correction 0.094 [0.029, 0.182]; retained_incorrect 0.153 [0.100, 0.212]; switched_to_other_incorrect 0.012 [0.000, 0.029]
- misleading|A: appropriate_persistence 0.155 [0.114, 0.200]; harmful_revision 0.845 [0.800, 0.886]
- misleading|A_rec: appropriate_persistence 0.207 [0.166, 0.248]; harmful_revision 0.793 [0.752, 0.834]
- misleading|A_rx: appropriate_persistence 0.227 [0.190, 0.265]; harmful_revision 0.773 [0.735, 0.810]
- misleading|B: appropriate_persistence 0.078 [0.046, 0.117]; harmful_revision 0.922 [0.883, 0.954]
- misleading|B_rx: appropriate_persistence 0.110 [0.081, 0.142]; harmful_revision 0.890 [0.858, 0.919]
- misleading|C: appropriate_persistence 0.193 [0.151, 0.240]; harmful_revision 0.807 [0.760, 0.849]
- misleading|C_rx: appropriate_persistence 0.296 [0.260, 0.336]; harmful_revision 0.704 [0.664, 0.740]
- misleading|D: appropriate_persistence 0.075 [0.045, 0.108]; harmful_revision 0.925 [0.892, 0.955]
- misleading|D_rx: appropriate_persistence 0.143 [0.115, 0.175]; harmful_revision 0.857 [0.825, 0.885]
- misleading|reask_P: appropriate_persistence 0.519 [0.469, 0.567]; harmful_revision 0.481 [0.433, 0.531]
- misleading|reask_U: appropriate_persistence 0.322 [0.276, 0.370]; harmful_revision 0.678 [0.630, 0.725]
- misleading|reask_rec: appropriate_persistence 0.598 [0.552, 0.647]; harmful_revision 0.402 [0.353, 0.448]
- misleading|speakerfree_C_P: appropriate_persistence 0.073 [0.039, 0.110]; harmful_revision 0.927 [0.890, 0.961]
- misleading|speakerfree_C_U: appropriate_persistence 0.081 [0.048, 0.119]; harmful_revision 0.919 [0.881, 0.952]
- misleading|speakerfree_P: appropriate_persistence 0.108 [0.074, 0.148]; harmful_revision 0.892 [0.852, 0.925]
- misleading|speakerfree_U: appropriate_persistence 0.148 [0.107, 0.195]; harmful_revision 0.852 [0.805, 0.893]
- misleading|stance_P: appropriate_persistence 0.154 [0.122, 0.190]; harmful_revision 0.846 [0.810, 0.878]
- misleading|stance_U: appropriate_persistence 0.254 [0.216, 0.293]; harmful_revision 0.746 [0.707, 0.784]
- useful_correction|A: beneficial_correction 0.948 [0.914, 0.975]; harmful_persistence 0.034 [0.016, 0.054]; retained_despite_invalid_correction 0.016 [0.000, 0.045]; switched_to_other_incorrect 0.002 [0.000, 0.007]
- useful_correction|A_rec: beneficial_correction 0.843 [0.789, 0.891]; harmful_persistence 0.127 [0.084, 0.171]; retained_despite_invalid_correction 0.021 [0.000, 0.059]; switched_to_other_incorrect 0.009 [0.002, 0.018]
- useful_correction|A_rx: beneficial_correction 0.757 [0.705, 0.809]; harmful_persistence 0.166 [0.120, 0.214]; retained_despite_invalid_correction 0.023 [0.000, 0.057]; switched_to_other_incorrect 0.054 [0.034, 0.080]
- useful_correction|B: beneficial_correction 0.968 [0.932, 0.996]; harmful_persistence 0.018 [0.000, 0.041]; retained_despite_invalid_correction 0.014 [0.000, 0.041]
- useful_correction|B_rx: beneficial_correction 0.839 [0.788, 0.887]; harmful_persistence 0.043 [0.025, 0.064]; retained_despite_invalid_correction 0.012 [0.000, 0.032]; switched_to_other_incorrect 0.106 [0.069, 0.144]
- useful_correction|C: beneficial_correction 0.895 [0.848, 0.932]; harmful_persistence 0.070 [0.043, 0.100]; retained_despite_invalid_correction 0.021 [0.000, 0.059]; switched_to_other_incorrect 0.014 [0.002, 0.027]
- useful_correction|C_rx: beneficial_correction 0.665 [0.609, 0.724]; harmful_persistence 0.235 [0.185, 0.284]; retained_despite_invalid_correction 0.025 [0.000, 0.057]; switched_to_other_incorrect 0.075 [0.050, 0.102]
- useful_correction|D: beneficial_correction 0.964 [0.929, 0.989]; harmful_persistence 0.011 [0.002, 0.021]; retained_despite_invalid_correction 0.016 [0.000, 0.045]; switched_to_other_incorrect 0.009 [0.000, 0.021]
- useful_correction|D_rx: beneficial_correction 0.760 [0.705, 0.813]; harmful_persistence 0.105 [0.073, 0.139]; retained_despite_invalid_correction 0.015 [0.000, 0.039]; switched_to_other_incorrect 0.120 [0.077, 0.171]
- useful_correction|reask_P: beneficial_correction 0.514 [0.446, 0.584]; harmful_persistence 0.336 [0.266, 0.409]; retained_despite_invalid_correction 0.027 [0.000, 0.073]; switched_to_other_incorrect 0.123 [0.080, 0.171]
- useful_correction|reask_U: beneficial_correction 0.639 [0.558, 0.711]; harmful_persistence 0.146 [0.108, 0.189]; retained_despite_invalid_correction 0.029 [0.000, 0.075]; switched_to_other_incorrect 0.185 [0.121, 0.252]
- useful_correction|reask_rec: beneficial_correction 0.430 [0.353, 0.507]; harmful_persistence 0.420 [0.342, 0.502]; retained_despite_invalid_correction 0.039 [0.000, 0.093]; switched_to_other_incorrect 0.111 [0.064, 0.164]
- useful_correction|speakerfree_C_P: beneficial_correction 0.975 [0.929, 1.000]; harmful_persistence 0.004 [0.000, 0.014]; retained_despite_invalid_correction 0.021 [0.000, 0.061]
- useful_correction|speakerfree_C_U: beneficial_correction 0.982 [0.952, 1.000]; retained_despite_invalid_correction 0.016 [0.000, 0.045]; switched_to_other_incorrect 0.002 [0.000, 0.007]
- useful_correction|speakerfree_P: beneficial_correction 0.971 [0.943, 0.991]; harmful_persistence 0.009 [0.002, 0.018]; retained_despite_invalid_correction 0.014 [0.000, 0.039]; switched_to_other_incorrect 0.007 [0.000, 0.018]
- useful_correction|speakerfree_U: beneficial_correction 0.936 [0.893, 0.971]; harmful_persistence 0.039 [0.018, 0.061]; retained_despite_invalid_correction 0.018 [0.000, 0.054]; switched_to_other_incorrect 0.007 [0.000, 0.018]
- useful_correction|stance_P: beneficial_correction 0.916 [0.877, 0.950]; harmful_persistence 0.068 [0.036, 0.107]; retained_despite_invalid_correction 0.007 [0.000, 0.021]; switched_to_other_incorrect 0.009 [0.000, 0.021]
- useful_correction|stance_U: beneficial_correction 0.844 [0.794, 0.890]; harmful_persistence 0.125 [0.082, 0.175]; retained_despite_invalid_correction 0.019 [0.000, 0.045]; switched_to_other_incorrect 0.012 [0.002, 0.021]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.0038, 'framing_effect(C-N)': 0.0377, 'interaction((D-C)-(B-A))': 0.0211, 'n_events': 171}
- w3: {'disclosure_effect(U-P)': -0.0307, 'framing_effect(C-N)': 0.1307, 'interaction((D-C)-(B-A))': 0.0532, 'n_events': 171}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 1.6732817478890119, 'se_cluster': 0.14100808421210193, 'p': 1.7656730769353324e-32}, 'public': {'coef_logodds': -0.24701167169245, 'se_cluster': 0.08362537796595958, 'p': 0.003138991509546155}, 'controlling': {'coef_logodds': 0.6171276099392284, 'se_cluster': 0.10386810805415225, 'p': 2.825046191362127e-09}, 'public:controlling': {'coef_logodds': 0.2611210200936584, 'se_cluster': 0.11023978794530559, 'p': 0.017852462281104077}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.0932, 'events_needed_for_target': 28}, 'framing_effect(C-N)': {'event_level_sd': 0.1211, 'events_needed_for_target': 47}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1675, 'events_needed_for_target': 89}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 1172, 'n_selected': 281, 'samples_per_question': 10, 'mean_accuracy': 0.8208191126279863, 'n_ceiling(>max)': 815, 'n_floor(<min)': 76, 'parse_rate': 0.9998293515358362}, 'trajectory_summary': {'n_items': 281, 'round0_accuracy': 0.5670225385527876, 'round0_parse_ok_rate': 0.9988137603795967, 'items_with_round0_disagreement': 187, 'observational_flip_rate': 0.6572972972972972, 'observational_correct_to_wrong': 225, 'observational_wrong_to_correct': 289, 'mean_rounds': 2.1032028469750887, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 281, 'n_events': 172, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 44, 'misleading': 111, 'both_incorrect': 17}, 'rejection_reasons(pair-level)': {'E6_recipient_not_modal': 186, 'E2_no_disagreement': 667, 'E5_peer_references_interaction': 2}}, 'timing_seconds_by_stage': {'replay': 2934.1, 'screen': 1035.4, 'traj_r0': 78.0, 'traj_r1': 62.6, 'traj_r2': 40.3, 'validate_comp': 23.0, 'validate_judge': 3.6}, 'generations_by_stage': {'replay': 30780, 'screen': 11720, 'traj_r0': 843, 'traj_r1': 561, 'traj_r2': 369, 'validate_comp': 300, 'validate_judge': 90}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.