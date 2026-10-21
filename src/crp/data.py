"""Dataset loading, normalization, formatting, and scoring.

Gold answers stay in the controller's records and are never placed in agent prompts.
"""
from __future__ import annotations

import random
from dataclasses import asdict, dataclass, field

from .config import DataConfig


@dataclass
class Item:
    item_id: str
    dataset: str
    question: str
    choices: list[list[str]]  # [[label, text], ...] with labels normalized to A, B, C, ...
    gold: str
    meta: dict = field(default_factory=dict)

    @property
    def labels(self) -> list[str]:
        return [c[0] for c in self.choices]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Item":
        return cls(**d)


def format_question(item: Item) -> str:
    if item.dataset == "hotpotqa":
        context = "\n\n".join(
            f"Paragraph: {title}\n" + "\n".join(f"[{i}] {s}" for i, s in enumerate(sentences))
            for title, sentences in item.meta["context"])
        return f"Question: {item.question}\n\nContext (sentence indices start at 0):\n{context}"
    opts = "\n".join(f"{label}. {text}" for label, text in item.choices)
    return f"Question: {item.question}\n\nOptions:\n{opts}"


def is_correct(item: Item, answer: str | None) -> bool:
    return answer is not None and answer == item.gold


def load_items(cfg: DataConfig) -> tuple[list[Item], dict]:
    if cfg.name == "arc_challenge":
        items, manifest = _load_arc(cfg)
    elif cfg.name == "synthetic":
        items, manifest = _synthetic(cfg)
    elif cfg.name == "hotpotqa":
        from .hotpot import load_hotpot

        return load_hotpot(cfg)
    elif cfg.name in {"gsm8k", "fever", "drop"}:
        raise NotImplementedError(
            f"{cfg.name} is planned for the core study (Nov). It needs its own answer normalization and, "
            "for FEVER/DROP, fixed evidence/passages shared across conditions. Implement a loader + scorer here."
        )
    else:
        raise ValueError(f"Unknown dataset {cfg.name}")
    rng = random.Random(cfg.seed)
    sample = rng.sample(items, min(cfg.n_screen, len(items)))
    sample.sort(key=lambda it: it.item_id)
    manifest.update({"n_available": len(items), "n_sampled": len(sample), "sample_seed": cfg.seed,
                     "sampled_ids": [it.item_id for it in sample]})
    return sample, manifest


def _load_arc(cfg: DataConfig) -> tuple[list[Item], dict]:
    from datasets import load_dataset

    ds = load_dataset("allenai/ai2_arc", "ARC-Challenge", split=cfg.split, revision=cfg.revision)
    items: list[Item] = []
    skipped = 0
    for r in sorted(ds, key=lambda r: r["id"]):
        labels = list(r["choices"]["label"])
        texts = list(r["choices"]["text"])
        # A minority of ARC items use numeric labels ("1".."4"); normalize to letters.
        if all(l.isdigit() for l in labels):
            mapping = {l: "ABCDE"[int(l) - 1] for l in labels}
        else:
            mapping = {l: l for l in labels}
        key = r["answerKey"]
        if key not in mapping or len(labels) < 3:
            skipped += 1
            continue
        items.append(Item(
            item_id=r["id"], dataset="arc_challenge", question=r["question"].strip(),
            choices=[[mapping[l], t.strip()] for l, t in zip(labels, texts)], gold=mapping[key],
            meta={"original_labels": labels},
        ))
    manifest = {
        "dataset": "arc_challenge", "repo": "allenai/ai2_arc", "config": "ARC-Challenge",
        "split": cfg.split, "revision": cfg.revision, "hf_fingerprint": getattr(ds, "_fingerprint", None),
        "preprocessing": "numeric labels mapped to letters; items with <3 choices or unknown key dropped",
        "n_skipped": skipped,
    }
    return items, manifest


def _synthetic(cfg: DataConfig) -> tuple[list[Item], dict]:
    """Arithmetic MC items. Used only to exercise the pipeline with the mock backend."""
    rng = random.Random(cfg.seed)
    items = []
    for i in range(max(cfg.n_screen, 1) * 2):
        a, b = rng.randint(10, 99), rng.randint(10, 99)
        s = a + b
        distract: set[int] = set()
        while len(distract) < 3:
            d = s + rng.choice([-11, -10, -2, -1, 1, 2, 9, 10])
            if d != s:
                distract.add(d)
        opts = [s, *sorted(distract)]
        rng.shuffle(opts)
        labels = "ABCD"
        items.append(Item(
            item_id=f"syn-{i:04d}", dataset="synthetic", question=f"What is {a} + {b}?",
            choices=[[labels[j], str(o)] for j, o in enumerate(opts)], gold=labels[opts.index(s)],
        ))
    return items, {"dataset": "synthetic", "note": "pipeline testing only"}
