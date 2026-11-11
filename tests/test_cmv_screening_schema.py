import json
import unittest

from cmv_questions.screening_schema import FLAGS, SCREENING_SCHEMA, parse_screening


def proposal():
    return {**{key: True for key in FLAGS}, 'suitable': True,
            'domain': 'education', 'decision_description': 'University writing policy',
            'tradeoff': 'Accessibility and fair assessment', 'reason': 'Concrete institutional decision',
            'question': 'What policy should universities adopt on AI-assisted graded writing, and why?'}


class ScreeningSchemaTests(unittest.TestCase):
    def test_single_fenced_json_response(self):
        result = proposal()
        result['reason'] = 'A literal ``` inside a JSON string is preserved.'
        for label in ['json', 'JSON', '']:
            with self.subTest(label=label):
                wrapped = ' \n```' + label + '\r\n' + json.dumps(result) + '\r\n```\n '
                self.assertEqual(parse_screening(wrapped), result)

    def test_fence_does_not_allow_prose_multiple_blocks_or_invalid_json(self):
        payload = json.dumps(proposal())
        block = '```json\n' + payload + '\n```'
        for text in ['Here is the answer:\n' + block, block + '\nExplanation',
                     block + '\n' + block, '```python\n' + payload + '\n```',
                     '```json\n' + payload, '```json\n\n```',
                     '```json\n{"suitable": true,}\n```', '']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_screening(text)

    def test_fenced_outputs_still_require_valid_decisions(self):
        invalid = proposal()
        invalid.update(suitable=False, no_personal_advice=False)
        with self.assertRaisesRegex(ValueError, 'Rejected posts'):
            parse_screening('```json\n' + json.dumps(invalid) + '\n```')
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            parse_screening('```json\n{"suitable": true, "suitable": false}\n```')

    def test_valid_accept_and_reject(self):
        accepted = proposal()
        self.assertTrue(parse_screening(json.dumps(accepted))['suitable'])
        rejected = proposal()
        rejected.update(no_personal_advice=False, suitable=False, question='', reason='Personal treatment advice')
        self.assertFalse(parse_screening(json.dumps(rejected))['suitable'])

    def test_wrong_types_from_trial_are_rejected(self):
        for key, value in [('concrete_decision', 'An identifiable choice'),
                           ('multiple_defensible_answers', ['Option A', 'Option B']),
                           ('contestable', 'true'), ('contestable', 1)]:
            with self.subTest(key=key, value=value):
                result = proposal(); result[key] = value
                with self.assertRaisesRegex(ValueError, 'Boolean'):
                    parse_screening(json.dumps(result))

    def test_inconsistent_decisions_and_missing_fields_rejected(self):
        variants = []
        rejected = proposal(); rejected['no_personal_advice'] = False; variants.append(rejected)
        empty = proposal(); empty['question'] = ''; variants.append(empty)
        extra = proposal(); extra['unexpected'] = True; variants.append(extra)
        missing = proposal(); missing.pop('neutral_wording'); variants.append(missing)
        domain = proposal(); domain['domain'] = 'New invented domain'; variants.append(domain)
        for result in variants:
            with self.subTest(result=result):
                with self.assertRaises(ValueError): parse_screening(json.dumps(result))

    def test_schema_requires_every_field_and_disallows_extras(self):
        self.assertEqual(set(SCREENING_SCHEMA['required']), set(SCREENING_SCHEMA['properties']))
        self.assertFalse(SCREENING_SCHEMA['additionalProperties'])
        for key in FLAGS:
            self.assertEqual(SCREENING_SCHEMA['properties'][key]['type'], 'boolean')


if __name__ == '__main__':
    unittest.main()
