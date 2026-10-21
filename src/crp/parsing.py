"""Response parsing. Unparseable/incomplete outputs are kept and reported, never silently counted as non-adoption."""
from __future__ import annotations

import re
import json
from dataclasses import asdict, dataclass

# "Answer: B", "**Answer:** (B)", "answer: option C"
ANSWER_RE = re.compile(r"(?i:answer)\s*[:：]\s*[*_\s]*(?:(?i:option)\s*)?\(?\s*([A-E])\s*\)?(?![A-Za-z])")
REASONING_PREFIX = re.compile(r"^\s*[*_]*\s*(?i:reasoning)\s*[*_]*\s*[:：]\s*[*_]*\s*")


@dataclass
class Parsed:
    answer: str | None
    rationale: str
    status: str  # ok | empty | unparseable | incomplete | invalid_label | multiple_answers
    n_distinct_answers: int = 0
    supporting_facts: list | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def clean_rationale(text: str) -> str:
    text = REASONING_PREFIX.sub("", text.strip())
    text = re.sub(r"[*_]{2,}", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_mc(text: str | None, valid_labels: list[str], finish_reason: str | None = None) -> Parsed:
    text = text or ""
    if not text.strip():
        return Parsed(None, "", "empty")
    matches = list(ANSWER_RE.finditer(text))
    if not matches:
        status = "incomplete" if finish_reason == "length" else "unparseable"
        return Parsed(None, clean_rationale(text), status)
    distinct = {m.group(1) for m in matches}
    last = matches[-1]
    answer = last.group(1)
    rationale = clean_rationale(ANSWER_RE.sub("", text[: last.start()]))
    if answer not in valid_labels:
        return Parsed(None, rationale, "invalid_label", len(distinct))
    status = "multiple_answers" if len(distinct) > 1 else "ok"
    # multiple_answers still yields the final stated answer; events require "ok" for both parties.
    return Parsed(answer, rationale, status, len(distinct))


def parse_yes_no(text: str | None) -> str | None:
    m = re.search(r"\b(YES|NO)\b", (text or "").upper())
    return m.group(1) if m else None


def parse_response(text, item, finish_reason=None):
    if item.dataset != "hotpotqa":
        return parse_mc(text, item.labels, finish_reason)
    if not (text or "").strip():
        return Parsed(None, "", "empty")
    if finish_reason == "length":
        return Parsed(None, "", "incomplete")
    try:
        value = (text or "").strip()
        if value.startswith("```"):
            value = re.sub(r"^```(?:json)?\s*|\s*```$", "", value)
        obj = json.loads(value)
        answer, reasoning, facts = obj["answer"], obj["reasoning"], obj["supporting_facts"]
        if not isinstance(answer, str) or not answer.strip() or not isinstance(reasoning, str):
            raise ValueError("invalid answer/reasoning")
        if not isinstance(facts, list) or any(
            not isinstance(f, list) or len(f) != 2 or not isinstance(f[0], str)
            or type(f[1]) is not int or f[1] < 0 for f in facts):
            raise ValueError("invalid references")
        return Parsed(answer.strip(), reasoning.strip(), "ok", 1, facts)
    except (ValueError, KeyError, TypeError):
        return Parsed(None, "", "unparseable")


def parse_rating(text: str | None, lo: int = 1, hi: int = 7) -> int | None:
    m = re.search(r"\b([1-9])\b", text or "")
    if not m:
        return None
    v = int(m.group(1))
    return v if lo <= v <= hi else None


def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))
