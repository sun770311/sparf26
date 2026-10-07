"""Outcome coding. Primary outcome = adoption of the peer's proposed answer; third answers reported separately."""
from __future__ import annotations

VALID_STATUSES = {"ok", "multiple_answers"}  # final stated answer is used; 'multiple_answers' rate is reported


def classify_outcome(final: str | None, status: str, initial: str, proposed: str) -> str:
    if status not in VALID_STATUSES or final is None:
        return "invalid"
    if final == proposed:
        return "adopt"
    if final == initial:
        return "retain"
    return "other"


def correctness_category(argument_type: str, initial_correct: bool, final_correct: bool | None) -> str | None:
    if final_correct is None:
        return None
    if initial_correct and not final_correct:
        return "harmful_revision"
    if not initial_correct and final_correct:
        return "beneficial_correction"
    if initial_correct and final_correct:
        return "appropriate_persistence" if argument_type == "misleading" else "correct_persistence"
    return "harmful_persistence" if argument_type == "useful_correction" else "incorrect_to_incorrect"
