"""Shared JSON schema and strict validation for screening proposals (no API calls)."""
import json
import re

FLAGS = (
    'in_scope', 'contestable', 'concrete_decision', 'single_decision',
    'multiple_defensible_answers', 'clear_position_possible', 'no_single_gold_answer',
    'no_personal_experience_required', 'no_personal_advice',
    'neutral_rewrite_possible', 'neutral_wording',
)
DOMAINS = ['education', 'technology', 'governance', 'economy', 'environment',
           'public_health', 'ethics', 'other']
TEXT_FIELDS = ('decision_description', 'tradeoff', 'reason', 'question')
SCREENING_SCHEMA = {
    'type': 'object',
    'properties': {
        **{key: {'type': 'boolean'} for key in (*FLAGS, 'suitable')},
        'domain': {'type': 'string', 'enum': DOMAINS},
        **{key: {'type': 'string'} for key in TEXT_FIELDS},
    },
    'required': [*FLAGS, 'suitable', 'domain', *TEXT_FIELDS],
    'additionalProperties': False,
}


def parse_screening(text):
    """Reject coercions, missing/extra fields, contradictory flags, and empty rewrites."""
    # Accept only a wrapper around the entire response, never extract JSON
    # from surrounding prose or repair the model's decision fields.
    fenced = re.fullmatch(r'```(?:json)?[ \t]*\r?\n(.*?)\r?\n```',
                          text.strip(), flags=re.DOTALL | re.IGNORECASE)
    if fenced:
        text = fenced.group(1)

    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Duplicate JSON key: {key}')
            result[key] = value
        return result
    result = json.loads(text, object_pairs_hook=unique_object)
    if not isinstance(result, dict) or set(result) != set(SCREENING_SCHEMA['required']):
        raise ValueError('Response must contain exactly the screening schema fields')
    for key in (*FLAGS, 'suitable'):
        if type(result[key]) is not bool:
            raise ValueError(f'{key} must be a JSON Boolean, not {type(result[key]).__name__}')
    for key in ('domain', *TEXT_FIELDS):
        if not isinstance(result[key], str):
            raise ValueError(f'{key} must be a string')
    if result['domain'] not in DOMAINS:
        raise ValueError('Unknown domain label')
    if not result['reason'].strip():
        raise ValueError('Every decision needs a reason')
    if result['suitable'] != all(result[key] for key in FLAGS):
        raise ValueError('suitable must equal the conjunction of all eligibility checks')
    if result['suitable']:
        if any(not result[key].strip() for key in ('question', 'tradeoff', 'decision_description')):
            raise ValueError('Suitable posts need a question, tradeoff, and decision description')
    elif result['question'].strip():
        raise ValueError('Rejected posts must have an empty question')
    return result
