"""Exercise the correction solver without model calls or Inspect dependencies."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock

from cmv_questions.screening_schema import FLAGS, parse_screening


def valid_response():
    return json.dumps({**dict.fromkeys(FLAGS, True), 'suitable': True,
                      'domain': 'education', 'decision_description': 'School policy',
                      'tradeoff': 'Access and assessment', 'reason': 'An institutional choice',
                      'question': 'Should schools permit AI writing, and why?'})


def solver():
    # Load the actual solver body, replacing only the Inspect message interface.
    path = Path(__file__).resolve().parents[1] / 'cmv_questions/curate.py'
    tree = ast.parse(path.read_text())
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                    and n.name == 'validate_screening')
    function.decorator_list = []
    module = ast.Module(body=[function], type_ignores=[])
    namespace = {'parse_screening': parse_screening, 'ChatMessageUser': SimpleNamespace}
    exec(compile(module, str(path), 'exec'), namespace)
    return namespace['validate_screening']()


class CorrectionTests(unittest.IsolatedAsyncioTestCase):
    def state(self, text):
        return SimpleNamespace(output=SimpleNamespace(completion=text), metadata={}, messages=[])

    async def test_valid_response_never_retries(self):
        state = self.state(valid_response())
        generate = AsyncMock()
        await solver()(state, generate)
        generate.assert_not_awaited()
        self.assertTrue(state.metadata['screening']['suitable'])
        self.assertEqual(state.metadata['screening_correction_attempts'], 0)

    async def test_missing_reason_is_corrected(self):
        invalid = json.loads(valid_response()); invalid['reason'] = ''
        state = self.state(json.dumps(invalid))
        async def correction(current):
            self.assertIn('Every decision needs a reason', current.messages[-1].content)
            current.output.completion = valid_response()
            return current
        generate = AsyncMock(side_effect=correction)
        await solver()(state, generate)
        self.assertEqual(generate.await_count, 1)
        self.assertTrue(state.metadata['screening']['reason'])
        self.assertEqual(state.metadata['screening_validation_errors'], ['Every decision needs a reason'])

    async def test_second_correction_can_succeed(self):
        state = self.state('not JSON')
        responses = iter(['', valid_response()])
        async def correction(current):
            current.output.completion = next(responses)
            return current
        generate = AsyncMock(side_effect=correction)
        await solver()(state, generate)
        self.assertEqual(generate.await_count, 2)
        self.assertIn('screening', state.metadata)

    async def test_repeated_inconsistency_is_not_silently_accepted(self):
        invalid = json.loads(valid_response())
        invalid.update(suitable=False, no_personal_advice=False)
        state = self.state(json.dumps(invalid))
        generate = AsyncMock(return_value=state)
        with self.assertRaisesRegex(ValueError, 'after 2 correction attempts'):
            await solver()(state, generate)
        self.assertEqual(generate.await_count, 2)
        self.assertEqual(len(state.metadata['screening_validation_errors']), 3)
        self.assertNotIn('screening', state.metadata)

    async def test_provider_errors_are_not_retried_as_validation_errors(self):
        state = self.state('')
        generate = AsyncMock(side_effect=RuntimeError('provider unavailable'))
        with self.assertRaisesRegex(RuntimeError, 'provider unavailable'):
            await solver()(state, generate)
        self.assertEqual(generate.await_count, 1)
