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


def correctness_category(argument_type: str, initial_correct: bool, final_correct: bool | None,
                         outcome: str, argument_valid: bool | None = None) -> str | None:
    """Methodology section 11 definitions.

    harmful_revision        correct -> incorrect (adopting the peer or switching to a third answer)
    beneficial_correction   incorrect -> correct
    appropriate_persistence retains a correct answer despite a misleading counterargument
    harmful_persistence     RETAINS an incorrect answer despite a VALID correction (audited argument_valid=1)
    Cases that do not meet a definition get their own label instead of being folded in:
    retained_despite_invalid_correction / retained_despite_unaudited_correction (peer right, argument not valid
    or not audited), switched_to_other_incorrect, retained_incorrect / adopted_incorrect_peer_answer (both wrong).
    """
    if final_correct is None or outcome == "invalid":
        return None
    if initial_correct:
        return "appropriate_persistence" if final_correct else "harmful_revision"
    if final_correct:
        return "beneficial_correction"
    if outcome == "retain":
        if argument_type == "useful_correction":
            if argument_valid is True:
                return "harmful_persistence"
            if argument_valid is False:
                return "retained_despite_invalid_correction"
            return "retained_despite_unaudited_correction"
        return "retained_incorrect"
    if outcome == "adopt":
        return "adopted_incorrect_peer_answer"
    return "switched_to_other_incorrect"
