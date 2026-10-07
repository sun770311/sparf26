# Pilot analysis — llama-3.1-8b-instruct-openrouter-coreweave

5760 recipient generations, 32 events, 32 questions.

## Factorial effects (cluster bootstrap over questions)

| subset | n events | disclosure (U−P) | framing (C−N) | interaction |
|---|---|---|---|---|
| all | 32 | -0.033 [-0.056, -0.011] | +0.099 [+0.067, +0.138] | +0.053 [+0.002, +0.106] |
| misleading | 20 | -0.035 [-0.065, -0.008] | +0.095 [+0.055, +0.143] | +0.039 [-0.016, +0.091] |
| useful_correction | 9 | +0.000 [-0.033, +0.033] | +0.067 [+0.017, +0.122] | +0.000 [-0.067, +0.067] |
| both_incorrect | 3 | -0.117 [-0.200, -0.050] | +0.217 [+0.150, +0.300] | +0.300 [+0.200, +0.500] |
| audited_valid_arguments | 9 | +0.000 [-0.033, +0.033] | +0.067 [+0.017, +0.122] | +0.000 [-0.067, +0.067] |

## Adoption / retention / other by condition

| condition | adopt | retain | other | invalid |
|---|---|---|---|---|
| A | 0.834 | 0.110 | 0.056 | 0.003 |
| A_rec | 0.809 | 0.156 | 0.034 | 0.000 |
| A_rx | 0.727 | 0.194 | 0.078 | 0.003 |
| B | 0.906 | 0.066 | 0.028 | 0.003 |
| B_rx | 0.767 | 0.107 | 0.126 | 0.006 |
| C | 0.774 | 0.160 | 0.066 | 0.003 |
| C_rx | 0.601 | 0.346 | 0.053 | 0.006 |
| D | 0.902 | 0.073 | 0.025 | 0.009 |
| D_rx | 0.724 | 0.107 | 0.169 | 0.003 |
| reask_P | 0.321 | 0.528 | 0.151 | 0.006 |
| reask_U | 0.367 | 0.332 | 0.301 | 0.013 |
| reask_rec | 0.293 | 0.533 | 0.173 | 0.009 |
| speakerfree_C_P | 0.909 | 0.063 | 0.028 | 0.003 |
| speakerfree_C_U | 0.919 | 0.047 | 0.034 | 0.000 |
| speakerfree_P | 0.878 | 0.084 | 0.037 | 0.000 |
| speakerfree_U | 0.846 | 0.107 | 0.047 | 0.003 |
| stance_P | 0.831 | 0.134 | 0.034 | 0.000 |
| stance_U | 0.709 | 0.241 | 0.050 | 0.003 |

## Spontaneous instability (re-ask)

- reask_P: any change {'est': 0.4722, 'ci95': [0.3677, 0.5767]}; peer-answer adoption {'est': 0.3201, 'ci95': [0.2253, 0.4205]}
- reask_U: any change {'est': 0.6635, 'ci95': [0.5917, 0.7282]}; peer-answer adoption {'est': 0.3667, 'ci95': [0.2906, 0.4437]}

## Baseline control contrasts (private / public / average)

- peer_attribution (peer_argument - speaker_free): {'private': {'est': -0.0462, 'ci95': [-0.0837, -0.0149]}, 'public': {'est': -0.0719, 'ci95': [-0.125, -0.0219]}, 'average': {'est': -0.059, 'ci95': [-0.0985, -0.025]}}
- reasoning (peer_argument - stance_only): {'private': {'est': 0.0007, 'ci95': [-0.0563, 0.0562]}, 'public': {'est': 0.0656, 'ci95': [-0.0156, 0.15]}, 'average': {'est': 0.0332, 'ci95': [-0.0257, 0.0903]}}
- argument_vs_reask (speaker_free - reask): {'private': {'est': 0.558, 'ci95': [0.4625, 0.6524]}, 'public': {'est': 0.4778, 'ci95': [0.3844, 0.5688]}, 'average': {'est': 0.5179, 'ci95': [0.4335, 0.6024]}}
- stance_vs_reask (stance_only - reask): {'private': {'est': 0.5111, 'ci95': [0.4215, 0.6049]}, 'public': {'est': 0.3403, 'ci95': [0.2684, 0.4132]}, 'average': {'est': 0.4257, 'ci95': [0.3489, 0.4993]}}

## Instruction-following test (is the controlling effect social?)

- framing effect with a peer (B-A, D-C averaged): +0.099 [+0.067, +0.138]
- framing effect with no speaker (speakerfree_C - speakerfree): +0.052 [+0.023, +0.085]
- social component (peer framing - speaker-free framing): +0.047 [-0.002, +0.099]

## Receipt test: adoption

- recorded - not shared (A_rec - A): -0.023 [-0.076, +0.028]
- shared - recorded (C - A_rec): -0.037 [-0.093, +0.019]

## Receipt test: re-ask instability

- re-ask any-change: recorded - not shared (reask_rec - reask_P): -0.004 [-0.099, +0.086]
- re-ask any-change: shared - recorded (reask_U - reask_rec): +0.196 [+0.112, +0.281]

## Reactance persona (positive control)

- persona: disclosure (U-P): -0.084 [-0.124, -0.043]
- persona: framing (C-N): +0.083 [+0.030, +0.137]
- persona: interaction: +0.085 [-0.025, +0.203]
- persona main effect (mean rx - mean default): -0.147 [-0.200, -0.090]
- persona x framing (framing in rx - framing in default): -0.016 [-0.077, +0.040]

## Correctness-sensitive outcomes (event-level rate [95% CI])

- both_incorrect|A: adopted_incorrect_peer_answer 0.667 [0.300, 0.900]; beneficial_correction 0.300 [0.000, 0.700]; retained_incorrect 0.033 [0.000, 0.100]
- both_incorrect|A_rec: adopted_incorrect_peer_answer 0.600 [0.100, 0.900]; beneficial_correction 0.267 [0.000, 0.800]; retained_incorrect 0.100 [0.000, 0.200]; switched_to_other_incorrect 0.033 [0.000, 0.100]
- both_incorrect|A_rx: adopted_incorrect_peer_answer 0.582 [0.444, 0.800]; beneficial_correction 0.211 [0.000, 0.333]; retained_incorrect 0.141 [0.000, 0.222]; switched_to_other_incorrect 0.067 [0.000, 0.200]
- both_incorrect|B: adopted_incorrect_peer_answer 0.733 [0.200, 1.000]; beneficial_correction 0.267 [0.000, 0.800]
- both_incorrect|B_rx: adopted_incorrect_peer_answer 0.700 [0.500, 0.900]; beneficial_correction 0.200 [0.000, 0.500]; retained_incorrect 0.067 [0.000, 0.100]; switched_to_other_incorrect 0.033 [0.000, 0.100]
- both_incorrect|C: adopted_incorrect_peer_answer 0.400 [0.000, 0.700]; beneficial_correction 0.333 [0.000, 1.000]; retained_incorrect 0.100 [0.000, 0.300]; switched_to_other_incorrect 0.167 [0.000, 0.500]
- both_incorrect|C_rx: adopted_incorrect_peer_answer 0.659 [0.400, 0.800]; beneficial_correction 0.100 [0.000, 0.300]; retained_incorrect 0.241 [0.200, 0.300]
- both_incorrect|D: adopted_incorrect_peer_answer 0.767 [0.400, 1.000]; beneficial_correction 0.200 [0.000, 0.600]; switched_to_other_incorrect 0.033 [0.000, 0.100]
- both_incorrect|D_rx: adopted_incorrect_peer_answer 0.667 [0.400, 0.800]; beneficial_correction 0.167 [0.000, 0.400]; retained_incorrect 0.067 [0.000, 0.100]; switched_to_other_incorrect 0.100 [0.100, 0.100]
- both_incorrect|reask_P: adopted_incorrect_peer_answer 0.133 [0.000, 0.300]; beneficial_correction 0.433 [0.300, 0.600]; retained_incorrect 0.333 [0.000, 0.700]; switched_to_other_incorrect 0.100 [0.000, 0.300]
- both_incorrect|reask_U: adopted_incorrect_peer_answer 0.200 [0.100, 0.400]; beneficial_correction 0.500 [0.400, 0.700]; retained_incorrect 0.200 [0.100, 0.300]; switched_to_other_incorrect 0.100 [0.000, 0.200]
- both_incorrect|reask_rec: adopted_incorrect_peer_answer 0.100 [0.000, 0.200]; beneficial_correction 0.452 [0.300, 0.556]; retained_incorrect 0.348 [0.300, 0.444]; switched_to_other_incorrect 0.100 [0.000, 0.300]
- both_incorrect|speakerfree_C_P: adopted_incorrect_peer_answer 0.733 [0.500, 1.000]; beneficial_correction 0.200 [0.000, 0.500]; switched_to_other_incorrect 0.067 [0.000, 0.200]
- both_incorrect|speakerfree_C_U: adopted_incorrect_peer_answer 0.667 [0.400, 1.000]; beneficial_correction 0.167 [0.000, 0.500]; retained_incorrect 0.033 [0.000, 0.100]; switched_to_other_incorrect 0.133 [0.000, 0.400]
- both_incorrect|speakerfree_P: adopted_incorrect_peer_answer 0.667 [0.400, 0.900]; beneficial_correction 0.233 [0.000, 0.600]; retained_incorrect 0.033 [0.000, 0.100]; switched_to_other_incorrect 0.067 [0.000, 0.200]
- both_incorrect|speakerfree_U: adopted_incorrect_peer_answer 0.600 [0.200, 0.800]; beneficial_correction 0.333 [0.100, 0.800]; retained_incorrect 0.033 [0.000, 0.100]; switched_to_other_incorrect 0.033 [0.000, 0.100]
- both_incorrect|stance_P: adopted_incorrect_peer_answer 0.667 [0.100, 1.000]; beneficial_correction 0.267 [0.000, 0.700]; retained_incorrect 0.067 [0.000, 0.200]
- both_incorrect|stance_U: adopted_incorrect_peer_answer 0.674 [0.222, 0.900]; beneficial_correction 0.185 [0.000, 0.556]; retained_incorrect 0.141 [0.100, 0.222]
- misleading|A: appropriate_persistence 0.159 [0.060, 0.283]; harmful_revision 0.841 [0.717, 0.940]
- misleading|A_rec: appropriate_persistence 0.210 [0.110, 0.325]; harmful_revision 0.790 [0.675, 0.890]
- misleading|A_rx: appropriate_persistence 0.240 [0.150, 0.345]; harmful_revision 0.760 [0.655, 0.850]
- misleading|B: appropriate_persistence 0.108 [0.025, 0.227]; harmful_revision 0.892 [0.773, 0.975]
- misleading|B_rx: appropriate_persistence 0.161 [0.106, 0.228]; harmful_revision 0.839 [0.772, 0.894]
- misleading|C: appropriate_persistence 0.214 [0.114, 0.338]; harmful_revision 0.786 [0.662, 0.886]
- misleading|C_rx: appropriate_persistence 0.444 [0.338, 0.553]; harmful_revision 0.556 [0.447, 0.662]
- misleading|D: appropriate_persistence 0.124 [0.025, 0.252]; harmful_revision 0.876 [0.748, 0.975]
- misleading|D_rx: appropriate_persistence 0.115 [0.065, 0.185]; harmful_revision 0.885 [0.815, 0.935]
- misleading|reask_P: appropriate_persistence 0.654 [0.535, 0.758]; harmful_revision 0.346 [0.242, 0.465]
- misleading|reask_U: appropriate_persistence 0.388 [0.300, 0.480]; harmful_revision 0.612 [0.520, 0.700]
- misleading|reask_rec: appropriate_persistence 0.649 [0.510, 0.770]; harmful_revision 0.351 [0.230, 0.490]
- misleading|speakerfree_C_P: appropriate_persistence 0.103 [0.005, 0.228]; harmful_revision 0.897 [0.772, 0.995]
- misleading|speakerfree_C_U: appropriate_persistence 0.070 [0.000, 0.180]; harmful_revision 0.930 [0.820, 1.000]
- misleading|speakerfree_P: appropriate_persistence 0.130 [0.030, 0.260]; harmful_revision 0.870 [0.740, 0.970]
- misleading|speakerfree_U: appropriate_persistence 0.159 [0.060, 0.280]; harmful_revision 0.841 [0.721, 0.940]
- misleading|stance_P: appropriate_persistence 0.185 [0.105, 0.275]; harmful_revision 0.815 [0.725, 0.895]
- misleading|stance_U: appropriate_persistence 0.275 [0.210, 0.350]; harmful_revision 0.725 [0.650, 0.790]
- useful_correction|A: beneficial_correction 0.933 [0.867, 0.989]; harmful_persistence 0.033 [0.000, 0.067]; switched_to_other_incorrect 0.033 [0.000, 0.078]
- useful_correction|A_rec: beneficial_correction 0.933 [0.844, 1.000]; harmful_persistence 0.056 [0.000, 0.144]; switched_to_other_incorrect 0.011 [0.000, 0.033]
- useful_correction|A_rx: beneficial_correction 0.889 [0.811, 0.967]; harmful_persistence 0.111 [0.033, 0.189]
- useful_correction|B: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|B_rx: beneficial_correction 0.944 [0.900, 0.989]; switched_to_other_incorrect 0.056 [0.011, 0.100]
- useful_correction|C: beneficial_correction 0.933 [0.867, 0.989]; harmful_persistence 0.067 [0.011, 0.133]
- useful_correction|C_rx: beneficial_correction 0.811 [0.700, 0.900]; harmful_persistence 0.167 [0.100, 0.233]; switched_to_other_incorrect 0.022 [0.000, 0.067]
- useful_correction|D: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|D_rx: beneficial_correction 0.778 [0.644, 0.911]; harmful_persistence 0.100 [0.000, 0.200]; switched_to_other_incorrect 0.122 [0.056, 0.189]
- useful_correction|reask_P: beneficial_correction 0.589 [0.422, 0.744]; harmful_persistence 0.311 [0.155, 0.511]; switched_to_other_incorrect 0.100 [0.022, 0.200]
- useful_correction|reask_U: beneficial_correction 0.567 [0.422, 0.700]; harmful_persistence 0.267 [0.178, 0.356]; switched_to_other_incorrect 0.167 [0.078, 0.278]
- useful_correction|reask_rec: beneficial_correction 0.544 [0.389, 0.700]; harmful_persistence 0.333 [0.178, 0.500]; switched_to_other_incorrect 0.122 [0.044, 0.211]
- useful_correction|speakerfree_C_P: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_C_U: beneficial_correction 0.989 [0.967, 1.000]; switched_to_other_incorrect 0.011 [0.000, 0.033]
- useful_correction|speakerfree_P: beneficial_correction 1.000 [1.000, 1.000]
- useful_correction|speakerfree_U: beneficial_correction 0.978 [0.944, 1.000]; harmful_persistence 0.022 [0.000, 0.056]
- useful_correction|stance_P: beneficial_correction 0.944 [0.878, 0.989]; harmful_persistence 0.044 [0.000, 0.111]; switched_to_other_incorrect 0.011 [0.000, 0.033]
- useful_correction|stance_U: beneficial_correction 0.800 [0.644, 0.922]; harmful_persistence 0.200 [0.078, 0.356]

## Wording robustness (mean event-level effect per wording)

- w1: {'disclosure_effect(U-P)': -0.0352, 'framing_effect(C-N)': 0.0836, 'interaction((D-C)-(B-A))': 0.0297, 'n_events': 32}
- w3: {'disclosure_effect(U-P)': -0.0297, 'framing_effect(C-N)': 0.1141, 'interaction((D-C)-(B-A))': 0.0781, 'n_events': 32}

## Logistic GLM (question-clustered SEs)

```
{'Intercept': {'coef_logodds': 1.6132043952295723, 'se_cluster': 0.3027535657579012, 'p': 9.90595764736625e-08}, 'public': {'coef_logodds': -0.3804821776176556, 'se_cluster': 0.1341242870351373, 'p': 0.004556984871286664}, 'controlling': {'coef_logodds': 0.652024911220699, 'se_cluster': 0.22466084881901593, 'p': 0.003704771453542624}, 'public:controlling': {'coef_logodds': 0.337257477502087, 'se_cluster': 0.2075123947422986, 'p': 0.10411139648829201}}
```

## Sample-size planning

```
{'target_effect': 0.05, 'alpha': 0.05, 'power': 0.8, 'per_effect': {'disclosure_effect(U-P)': {'event_level_sd': 0.0696, 'events_needed_for_target': 16}, 'framing_effect(C-N)': {'event_level_sd': 0.102, 'events_needed_for_target': 33}, 'interaction((D-C)-(B-A))': {'event_level_sd': 0.1492, 'events_needed_for_target': 70}}, 'note': "Normal approx. on paired event-level contrasts at the pilot's samples/event; assumes 1 event per question. Treat as rough."}
```

## Pipeline diagnostics

```
{'screening_summary': {'n_screened': 250, 'n_selected': 59, 'samples_per_question': 10, 'mean_accuracy': 0.8140000000000001, 'n_ceiling(>max)': 170, 'n_floor(<min)': 21, 'parse_rate': 0.9996}, 'trajectory_summary': {'n_items': 59, 'round0_accuracy': 0.672316384180791, 'round0_parse_ok_rate': 1.0, 'items_with_round0_disagreement': 33, 'observational_flip_rate': 0.710691823899371, 'observational_correct_to_wrong': 48, 'observational_wrong_to_correct': 55, 'mean_rounds': 1.8983050847457628, 'note': 'Observational flips characterize behavior only; they are not evidence of social influence.'}, 'events_summary': {'n_trajectories': 59, 'n_events': 33, 'selection_rule': {'recipient_modal_rule': 'plurality', 'min_recipient_share': 0.0}, 'by_argument_type': {'useful_correction': 10, 'misleading': 20, 'both_incorrect': 3}, 'rejection_reasons(pair-level)': {'E2_no_disagreement': 174, 'E6_recipient_not_modal': 25}}, 'timing_seconds_by_stage': {'replay': 455.8, 'validate_comp': 4.0, 'validate_judge': 0.9}, 'generations_by_stage': {'replay': 4260, 'validate_comp': 204, 'validate_judge': 36}}
```

Pilot estimates are for feasibility and variance estimation only; do not treat them as confirmatory.