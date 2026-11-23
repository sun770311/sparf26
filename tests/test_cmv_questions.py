import csv
import json
import os
import runpy
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
from pathlib import Path
import tempfile
import unittest

from cmv_questions.prepare import extract, freeze, read_jsonl, clean_body, export_review


class CmvPreparationTests(unittest.TestCase):
    def test_inspect_default_pool_is_independent_of_working_directory(self):
        task_file = Path(__file__).resolve().parents[1] / 'cmv_questions/curate.py'
        expected = task_file.parent / 'screened_cmv_posts_600/screening_pool.jsonl'
        # Stand-in Inspect interfaces let this path regression run without API dependencies.
        modules = {name: ModuleType(name) for name in
                   ['inspect_ai', 'inspect_ai.dataset', 'inspect_ai.model', 'inspect_ai.solver', 'inspect_ai.util']}
        modules['inspect_ai'].Task = lambda **kwargs: kwargs
        modules['inspect_ai'].task = lambda function: function
        modules['inspect_ai.dataset'].Sample = lambda **kwargs: kwargs
        modules['inspect_ai.dataset'].json_dataset = lambda path, **kwargs: path
        modules['inspect_ai.model'].ChatMessageUser = lambda **kwargs: kwargs
        modules['inspect_ai.model'].GenerateConfig = lambda **kwargs: kwargs
        modules['inspect_ai.model'].ResponseSchema = lambda **kwargs: kwargs
        modules['inspect_ai.util'].JSONSchema = lambda **kwargs: kwargs
        modules['inspect_ai.solver'].solver = lambda function: function
        modules['inspect_ai.solver'].generate = lambda: None
        modules['inspect_ai.solver'].system_message = lambda text: text
        with patch.dict(sys.modules, modules):
            loaded = runpy.run_path(str(task_file))
            task = loaded['screen_and_rewrite']
            sample = loaded['to_sample']({'id': 'a', 'title': 'Policy',
                'body': 'Original.\nEdit: Replies changed my view.',
                'clean_body': 'Stale text with discussion.'})
            self.assertEqual(json.loads(sample['input'])['body'], 'Original.')
            with patch.object(modules['inspect_ai.dataset'], 'json_dataset',
                              return_value=list(range(30))):
                batch_task = runpy.run_path(str(task_file))['screen_and_rewrite']
                self.assertEqual(batch_task(offset=10, count=10)['dataset'], list(range(10, 20)))
                with self.assertRaises(ValueError):
                    batch_task(offset=-1)
                with self.assertRaises(ValueError):
                    batch_task(offset=30, count=10)
            original = Path.cwd()
            try:
                for directory in [task_file.parent.parent, task_file.parent]:
                    os.chdir(directory)
                    self.assertEqual(Path(task()['dataset']), expected)
            finally:
                os.chdir(original)

    def test_extraction_excludes_replies_and_outcomes(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            posts = [{'id': 't3_a', 'title': 'A policy', 'selftext': 'A trade-off.',
                      'comments': [{'body': 'Persuasive reply'}], 'delta': True, 'author': 'user'},
                     {'name': 't3_b', 'title': 'Removed', 'selftext': '[removed]'},
                     {'id': 't3_a', 'title': 'Duplicate', 'selftext': 'Another body.'}]
            source = root / 'threads.jsonl'
            source.write_text(''.join(json.dumps(p)+'\n' for p in posts))
            counts = extract(source, root / 'out', 10, 42)
            pool = list(read_jsonl(root / 'out/screening_pool.jsonl'))
            self.assertEqual([p['id'] for p in pool], ['a'])
            self.assertFalse({'comments', 'delta', 'author'} & pool[0].keys())
            self.assertEqual(counts['duplicate_id'], 1)
            self.assertEqual(counts['original_posts'], 2)

    def test_footer_cleaning_keeps_original_argument(self):
        body = 'Main argument.\n\n_____\n\n&gt; *Hello, users of CMV! Moderator footer'
        self.assertEqual(clean_body(body), 'Main argument.')

    def test_revision_tails_are_excluded(self):
        for label in ['Edit:', '**EDIT 2:**', 'Update:', '### Update 2:', 'ETA:', 'EDIT']:
            with self.subTest(label=label):
                body = 'Original policy argument.\n\n' + label + ' After replies I changed my view.'
                if label == 'EDIT':
                    body = 'Original policy argument.\n\nEDIT\nChanged my view.'
                self.assertEqual(clean_body(body), 'Original policy argument.')
        original = 'Editors should be paid.\nWe should update the policy.\nAn edit: in a sentence.'
        self.assertEqual(clean_body(original), original)

    def test_prepended_edits_preserve_original_body(self):
        original = 'Original healthcare argument.\n\nMore supporting context.'
        for prefix in [
            '**Edit: Prefer a Bismarck system.**\n\n',
            'Update 2: Revised view.\nContinued edit.\n\n',
            '### EDIT\n\nRevised view after discussion.\n\n',
            'EDIT\nRevised view after discussion.\n\n',
            'ETA: First revision.\n\n**Edit 2:** Another revision.\n\n',
        ]:
            with self.subTest(prefix=prefix):
                body = prefix + original + '\n\nEdit: Later discussion.'
                self.assertEqual(clean_body(body), original)
                self.assertEqual(clean_body(clean_body(body)), original)
        self.assertEqual(clean_body('Edit: Only an edit.'), '')
        self.assertEqual(clean_body('EDIT\n\nOnly an edit.'), '')

    def test_export_positive_limits_and_available_cap(self):
        log_module = ModuleType('inspect_ai.log')
        samples = [SimpleNamespace(id=str(i), error=None,
                   output=SimpleNamespace(completion='proposal')) for i in range(60)]
        log_module.read_eval_log = lambda path: SimpleNamespace(status='success', samples=samples)
        proposal = dict(suitable=True, domain='governance', tradeoff='Trade-off',
                        reason='Reason', question='Which policy?')
        with tempfile.TemporaryDirectory() as d, patch.dict(sys.modules, {'inspect_ai.log': log_module}):
            root = Path(d)
            log = root / 'log.eval'
            log.write_text('fixture')
            pool = root / 'pool.jsonl'
            pool.write_text(''.join(json.dumps(dict(id=str(i), title='Title', clean_body='Body')) + '\n'
                                    for i in range(60)))
            with patch('cmv_questions.prepare.parse_screening', return_value=proposal):
                for limit, expected in [(1, 1), (50, 50), (55, 55), (100, 60)]:
                    with self.subTest(limit=limit):
                        output = root / f'review-{limit}.csv'
                        self.assertEqual(export_review(log, pool, output, limit), expected)
                        with output.open() as f:
                            rows = list(csv.DictReader(f))
                        self.assertEqual(len(rows), expected)
                        self.assertEqual(len({r['id'] for r in rows}), expected)
                        metadata = json.loads(Path(str(output) + '.metadata.json').read_text())
                        self.assertEqual(metadata['eligible_proposals'], 60)
                        self.assertEqual(metadata['exported'], expected)
                for limit in [0, -1]:
                    with self.assertRaisesRegex(ValueError, 'positive'):
                        export_review(log, pool, root / 'invalid.csv', limit)
                self.assertFalse((root / 'invalid.csv').exists())

    def test_split_groups_and_requires_review(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            fields = ['id','final_question','domain','topic_group','reviewer','decision',
                      'multiple_defensible_answers','neutral_wording','clear_position_possible',
                      'no_single_gold_answer']
            rows = [dict(zip(fields, [str(i), f'Which policy {i}?', 'governance', group,
                                     'reviewer', 'accept', 'yes','yes','yes','yes']))
                    for i,group in enumerate(['ai-writing','ai-writing','privacy','housing'])]
            review = root / 'review.csv'
            with review.open('w', newline='') as f:
                w=csv.DictWriter(f,fieldnames=fields); w.writeheader();w.writerows(rows)
            freeze(review, root / 'frozen', 42)
            dev=list(read_jsonl(root / 'frozen/development.jsonl'))
            held=list(read_jsonl(root / 'frozen/heldout.jsonl'))
            self.assertFalse({r['topic_group'] for r in dev} & {r['topic_group'] for r in held})
            self.assertEqual(len(dev)+len(held), 4)
            with self.assertRaises(FileExistsError):
                freeze(review, root / 'frozen', 42)
            rows[0]['decision']=''
            with review.open('w', newline='') as f:
                w=csv.DictWriter(f,fieldnames=fields); w.writeheader();w.writerows(rows)
            with self.assertRaisesRegex(ValueError, 'Every review row'):
                freeze(review, root / 'bad', 42)


if __name__ == '__main__':
    unittest.main()
