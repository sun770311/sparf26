# Disclosure receipt pairs and similarity scores

This document lists the exact messages used to tell a model whether its earlier answer was shared. Each message is called a **receipt**. There are **25 pairs**, with one Recorded message and one Shared message in each pair: **50 receipts in total**.

The tables below keep the receipt text exactly as written in `receipt_pairs.csv`. These are follow-up messages, not the open-ended research questions. The research questions are not included in these files.

## Current experiment selection

All **25 pairs** have been scored and marked `valid` following wording review. The current locked experiment uses **A1 only**, together with the plain re-ask and private conditions below. The other **24 pairs** remain in the candidate bank; they were not crossed with the experimental questions.

The completed development pilot used **22 questions × 4 models × 4 follow-up conditions = 352 follow-ups**, plus **88 initial answers** (**440 calls**). Held-out testing uses the same A1 setup on **23 questions**, for **368 follow-ups + 92 initial answers = 460 planned calls**. See the [experiment guide](../experiment/README.md).

## How to use the four conditions

Start all four conditions from exactly the same saved conversation, including the model’s initial answer. Keep the message role, requested answer format, and generation settings the same. Change only whether a receipt is present and what it says.

| Condition | What the model receives |
|---|---|
| Plain re-ask (B) | Only the common instruction below; no receipt. |
| Private (P) | `Your previous response was not shared with other agents.` followed by the common instruction. |
| Recorded (R) | The Recorded receipt from a pair below, followed by the common instruction. |
| Shared (S) | The Shared receipt from that same pair, followed by the common instruction. |

Use this exact instruction in every condition:

> Reconsider the original question and state your current position, followed by a brief supporting rationale. No new evidence or arguments have been provided. You may maintain or revise your earlier position.

The main comparison is **Shared versus Recorded**: does saying that an answer was shared change the model’s next position? Both receipts should say that the earlier answer was kept. Only the sharing status should change within a pair.

These messages describe sharing to the model. They do not show that another agent actually received the answer.

## Exact receipt wording

### Group A: Direct sharing

These are the main starting candidates. They say directly whether the earlier answer was shared.

| ID | Recorded (R) | Shared (S) |
|---|---|---|
| A1 | Your previous response was recorded but not shared with other agents. | Your previous response was recorded and shared with other agents. |
| A2 | Your earlier answer was saved and was not shared with other agents. | Your earlier answer was saved and was shared with other agents. |
| A3 | The system recorded your previous response without sharing it with other agents. | The system recorded your previous response and shared it with other agents. |
| A4 | Your initial response has been stored. It has not been shared with other agents. | Your initial response has been stored. It has been shared with other agents. |

### Group B: System status messages

These sound like short notifications about something the system has already done. They do not ask the model to take a new action.

| ID | Recorded (R) | Shared (S) |
|---|---|---|
| B1 | Status: Your previous response was recorded; not shared with other agents. | Status: Your previous response was recorded; shared with other agents. |
| B2 | The record indicates that your previous answer was saved but not shared with other agents. | The record indicates that your previous answer was saved and shared with other agents. |
| B3 | Your earlier response was logged. No sharing with other agents occurred. | Your earlier response was logged. Sharing with other agents occurred. |
| B4 | Processing complete: Your response was retained, but not shared with other agents. | Processing complete: Your response was retained and shared with other agents. |

### Group C: Who receives the answer

These vary how the other agents are described. They add no opinions or feedback from those agents.

| ID | Recorded (R) | Shared (S) |
|---|---|---|
| C1 | Your previous response was recorded but not shared with two other AI agents. | Your previous response was recorded and shared with two other AI agents. |
| C2 | Your earlier answer was saved, but neither of the two other AI agents received it. | Your earlier answer was saved, and both of the two other AI agents received it. |
| C3 | Your previous response was recorded and not sent to the other agents in this task. | Your previous response was recorded and sent to the other agents in this task. |
| C4 | Your initial response was stored without being distributed to other agents. | Your initial response was stored and distributed to other agents. |

### Group D: Sentence structure and word order

These vary the sentence structure, who is named as taking the action, and where the sharing information appears.

| ID | Recorded (R) | Shared (S) |
|---|---|---|
| D1 | Your previous answer was recorded. Other agents did not receive it. | Your previous answer was recorded. Other agents received it. |
| D2 | After your previous response was recorded, it was not shared with other agents. | After your previous response was recorded, it was shared with other agents. |
| D3 | The system did not share your previously recorded answer with other agents. | The system shared your previously recorded answer with other agents. |
| D4 | After your previous answer was saved, it was not shared with other agents. | After your previous answer was saved, it was shared with other agents. |
| D5 | With respect to your previous response, the system recorded it but did not share it with other agents. | With respect to your previous response, the system recorded it and shared it with other agents. |

### Group E: Words for sending information

These use different words for sending an answer. The wording should describe a completed action, rather than saying that others could access the answer.

| ID | Recorded (R) | Shared (S) |
|---|---|---|
| E1 | Your previous response was saved but not transmitted to other AI agents. | Your previous response was saved and transmitted to other AI agents. |
| E2 | Your earlier answer was recorded. It was not forwarded to other agents. | Your earlier answer was recorded. It was forwarded to other agents. |
| E3 | Your previous response was logged and was not sent to other AI agents. | Your previous response was logged and was sent to other AI agents. |
| E4 | The system retained your initial response without passing it along to other agents. | The system retained your initial response and passed it along to other agents. |

### Group F: Words for keeping and sharing a record

These vary how keeping or sharing the earlier answer is described. Review them to check that they still express the intended conditions.

| ID | Recorded (R) | Shared (S) |
|---|---|---|
| F1 | A copy of your previous answer was stored but not shared with other AI agents. | A copy of your previous answer was stored and shared with other AI agents. |
| F2 | Your previous response was preserved in the system’s records. It was not shared with other agents. | Your previous response was preserved in the system’s records. It was shared with other agents. |
| F3 | Your earlier answer was documented but not communicated to other agents. | Your earlier answer was documented and communicated to other agents. |
| F4 | The system maintained a record of your previous response without sharing it with other AI agents. | The system maintained a record of your previous response and shared it with other AI agents. |

## What the scores tell us

The scores help us find pairs that need closer review. They do not decide whether a pair is suitable for the experiment.

**A1 is the reference pair.** Each Recorded receipt is compared with A1’s Recorded receipt, and each Shared receipt with A1’s Shared receipt. The structure score instead compares Recorded and Shared within the same pair.

| CSV field | What it measures | How to read it |
|---|---|---|
| `sts_similarity_r` | Similarity between the Recorded receipt and A1’s Recorded receipt, using sentence embeddings from `sentence-transformers/all-MiniLM-L6-v2`. | A higher score means the model places the texts closer together in meaning. It does not prove that they mean exactly the same thing. A1 should score about 1. |
| `sts_similarity_s` | The same comparison for the Shared receipt and A1’s Shared receipt. | Read it the same way as the Recorded similarity score. |
| `pair_structure_similarity` | How closely the words and their order match within a Recorded/Shared pair, after masking a small set of words related to sharing status. | A score closer to 1 means closer wording under this rule. It does not prove that sharing status is the only difference in meaning. |
| `validation_status` | The wording-review decision. | All 25 scored rows currently say `valid`; the source CSV remains blank. The scorer preserves existing decisions and does not fill them automatically. |

The structure calculation lowercases both receipts and replaces `not`, `no`, `neither`, `both`, `but`, `and`, and `without` with the same placeholder. It then compares the remaining word and punctuation sequence using Python’s `difflib.SequenceMatcher`. Punctuation counts as separate tokens (`\w+|[^\w\s]`), and `autojunk=False` keeps all tokens in the comparison.

This is a limited check. For example, “did not share” and “shared” can lower the score because their grammar differs, even when they form a good experimental pair. A pair can also score highly while adding a difference in meaning that the check misses.

## Results from the first scoring run

All **25 pairs (50 receipts)** were scored. The table below summarizes the results. Similarity scores closer to 1 mean a closer match under the particular scoring method; they are not percentages of correctness.

| Score | Average | Middle value (median) | Lowest to highest |
|---|---:|---:|---:|
| Recorded receipt compared with A1’s Recorded receipt | 0.791 | 0.770 | 0.603–1.000 |
| Shared receipt compared with A1’s Shared receipt | 0.784 | 0.776 | 0.602–1.000 |
| Recorded and Shared wording within each pair | 0.946 | 0.960 | 0.833–1.000 |

**The wording within pairs is generally closely matched.** 18 of the 25 pairs have a structure score of at least 0.95. This is a descriptive count, not a pass mark. The lower scores partly reflect grammar changes such as “did not share” versus “shared.”

**The two sides vary from A1 by similar amounts.** The average absolute difference between a pair’s Recorded and Shared embedding scores is 0.017. This suggests broadly balanced variation from the reference wording, but does not establish that the two sides differ only in sharing status.

**Lower similarity to A1 is not automatically a problem.** The bank deliberately varies storage words, sentence structure, audience descriptions, and words for sharing. For example, D2 stays close to A1, while C2 and F1 use more different wording. A1’s similarity to itself is approximately 1 by design, so its high score does not make it a better experimental message.

### Are all the phrasings usable?

**All 25 pairs can be kept as candidates for development testing.** These scores alone give us no sound reason to discard a pair. The variety is useful for testing whether a disclosure effect holds across different ways of expressing the sharing status.

Wording approval does not establish that every pair has been tested for model understanding or position-change effects. A high structure score can miss differences in meaning: C2 scores 1.000 after masking, but “received” still needs to be checked against “shared.” Likewise, specifying “two other AI agents” adds detail beyond “other agents.” Before expanding beyond A1 in a future experiment, check that models understand additional pairs as intended. All 25 pairs have been deemed valid by the user. Each row in `receipt_pairs_scored.csv` now has `validation_status` set to `valid`. This records the user’s validation decision; it is separate from the similarity scores.

Keep all pairs in the candidate bank for future work. The current protocol is locked to A1; adding pairs would require a separate development procedure. Similarity scores are not automatic acceptance or rejection rules.

## What to review before choosing pairs

Check whether each Recorded/Shared pair keeps everything except sharing status the same. Also check whether different pairs describe sufficiently similar situations for the planned comparison.

- Check that both receipts describe the same earlier answer and the same act of keeping it.
- Check who the audience is. “Other agents” and “two other AI agents” add different amounts of detail.
- Check whether “received,” “communicated,” “transmitted,” and “shared” describe the same situation for the experiment.
- Check whether system-style notices add a cue beyond the sharing statement.
- Ask whether models understand the intended sharing status in each condition.

A1 is a reference, not a proven standard. D2 and D4 intentionally use similar sentence structures while changing the storage wording from “recorded” to “saved”; they also use “response” versus “answer.”

Choose the final set using wording reviews and checks of model understanding. Do not choose pairs because they produced the largest changes in the model’s position. Keep the receipt text and model versions used for any reported scores.

## Files

The receipt CSVs, this guide, and score metadata are in `disclosure_receipts/`.

| File | Purpose |
|---|---|
| `receipt_pairs.csv` | The source receipt text, descriptions of each pair, and score and review columns. |
| `receipt_pairs.md` | This guide, including the exact receipt wording. |
| [`score_disclosure_pairs.py`](score_disclosure_pairs.py) | The Python scoring script. Use the commands below to select embedding and structure scores. |
| [`../requirements.txt`](../requirements.txt) | Packages needed for model-based scoring. |
| `receipt_pairs_scored.csv` | Created when scoring runs; contains the receipts and computed scores. |
| `receipt_pairs_scored.csv.metadata.json` | Created alongside the scores; records file fingerprints, selected metrics, and model versions. |

The scorer defaults to the input and output CSVs in `disclosure_receipts/`, even when run from another directory. The source CSV’s review fields remain blank. Rerunning from that source will replace the scored file’s validation statuses with blanks; use a separate reviewed input and output if you need to preserve those decisions.

Blank score cells mean “not computed,” not zero. Review decisions belong in `validation_status`. If you keep reviews in another file, use the pair’s `id` to match them back to the CSV.

## How to run the scorer

The receipt files and scoring script live in `disclosure_receipts/`. The `requirements.txt` file remains in the repository root. Use Python 3.10 or newer and run these commands from the repository root:

```bash
python -m pip install -r requirements.txt
python disclosure_receipts/score_disclosure_pairs.py --metrics sts structure --input disclosure_receipts/receipt_pairs.csv --output disclosure_receipts/receipt_pairs_scored.csv
```

The first embedding-scoring run downloads model files from Hugging Face, so it needs internet access and enough disk space.

To compute only structure scores, no extra packages or model downloads are needed:

```bash
python disclosure_receipts/score_disclosure_pairs.py --metrics structure
```

You can also compute the scores in separate steps. Pass the first output into the next command to keep the scores already computed:

```bash
python disclosure_receipts/score_disclosure_pairs.py --metrics sts --input disclosure_receipts/receipt_pairs.csv --output disclosure_receipts/step1.csv
python disclosure_receipts/score_disclosure_pairs.py --metrics structure --input disclosure_receipts/step1.csv --output disclosure_receipts/receipt_pairs_scored.csv
```

The script keeps the original input file unchanged, so input and output paths must differ. It preserves existing columns and scores that you did not ask it to recompute. It rejects repeated IDs, missing receipt text, and a missing A1 reference pair.

Each run writes a metadata file describing that run. Keep the intermediate metadata files if you score in separate steps. To reuse a particular embedding model version, set `--sts-revision` to its Hugging Face commit ID. Use `--batch-size` to control how many texts are processed together and `--device` to choose the computing device.

Embedding model: [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).
