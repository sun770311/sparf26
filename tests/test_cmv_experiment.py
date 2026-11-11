import asyncio
import csv
import json
from pathlib import Path
import tempfile
import unittest

from experiment import run as e


class ExperimentTests(unittest.TestCase):
    def fixture(self, root):
        frozen=root/'frozen';frozen.mkdir()
        for split in ['development','heldout']:
            (frozen/f'{split}.jsonl').write_text(json.dumps({'id':split+'1','question':'Which policy, and why?',
                                                          'domain':'ethics','topic_group':split})+'\n')
        e.save(frozen/'split_manifest.json',{'files':{s+'.jsonl':e.digest(frozen/(s+'.jsonl')) for s in ['development','heldout']}})
        return frozen

    def fill(self, directory):
        p=directory/'position_review.csv'
        with p.open(newline='') as f:
            reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
        key=json.loads((directory/'review_key.json').read_text())
        for r in rows:
            r['reviewer']='tester';r['change']='qualified' if key[r['review_id']]['condition']=='S' else 'unchanged'
        with p.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

    def test_saved_branches_resume_review_and_heldout_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);frozen=self.fixture(root);out=root/'run'
            self.assertEqual(e.plan(out,frozen,3)['initial_calls'],2)
            calls=[]
            async def fake(model,messages,settings):
                calls.append((model,messages))
                return {'status':'ok','answer':'Maintain policy A.',
                        'assistant_message':{'role':'assistant','content':'Maintain policy A.'},'raw_output':{}}
            asyncio.run(e.run(out,generate=fake))
            self.assertEqual(len(calls),10)
            initial=[c for c in calls if len(c[1])==1]
            branches=[c for c in calls if len(c[1])==3]
            self.assertEqual(len(initial),2);self.assertEqual(len(branches),8)
            for model,messages in branches:
                original=next(m for mod,m in initial if mod==model)
                self.assertEqual(messages[:1],original)
                self.assertEqual(messages[1]['content'],'Maintain policy A.')
                self.assertTrue(messages[-1]['content'].endswith(e.REASK))
            asyncio.run(e.run(out,generate=fake));self.assertEqual(len(calls),10)
            self.assertEqual(e.review(out)['review_pairs'],8)
            with self.assertRaises(ValueError):e.summarize(out)
            self.fill(out);summary=e.summarize(out)
            for s in summary['models'].values():self.assertEqual(s['shared_minus_recorded_change_rate'],1)
            with self.assertRaises(ValueError):e.plan(root/'no_lock',frozen,split='heldout')
            lock=root/'protocol.json';e.lock_protocol(out,lock)
            e.plan(root/'heldout',frozen,0,split='heldout',locked=lock)
            self.assertEqual(json.loads((root/'heldout/plan.json').read_text())['questions'][0]['id'],'heldout1')
            with self.assertRaises(FileExistsError):e.review(out)
            data=json.loads((out/'plan.json').read_text());data['seed']+=1;e.save(out/'plan.json',data)
            with self.assertRaises(ValueError):asyncio.run(e.run(out,generate=fake))

    def test_initial_failure_never_generates_branches_or_locks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);frozen=self.fixture(root);out=root/'run';e.plan(out,frozen)
            calls=[]
            async def fake(model,messages,settings):
                calls.append(messages)
                if len(calls)==1:raise RuntimeError('network unavailable')
                return {'status':'ok','answer':'A','assistant_message':{'role':'assistant','content':'A'}}
            asyncio.run(e.run(out,generate=fake));self.assertEqual(len(calls),6)
            e.review(out);self.fill(out)
            summary=e.summarize(out);self.assertEqual(summary['missing_calls'],4)
            self.assertEqual(summary['run_status_counts']['error'],1)
            with self.assertRaises(ValueError):e.lock_protocol(out,root/'locked.json')

    def test_hotpot_models_keep_routing_and_question_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);frozen=self.fixture(root)
            e.plan(root/'original',frozen)
            e.plan(root/'hotpot',frozen,model_set='hotpot')
            original=json.loads((root/'original/plan.json').read_text())
            data=json.loads((root/'hotpot/plan.json').read_text())
            self.assertEqual(data['questions'],original['questions'])
            self.assertEqual(data['protocol']['receipts'],original['protocol']['receipts'])
            self.assertEqual(data['protocol']['generation'],original['protocol']['generation'])
            settings=data['protocol']['model_args']
            qwen=settings['openrouter/qwen/qwen3.5-9b']
            self.assertFalse(qwen['reasoning_enabled'])
            self.assertEqual(qwen['provider']['order'],['DeepInfra'])
            self.assertFalse(qwen['provider']['allow_fallbacks'])
            self.assertEqual(settings['openrouter/meta-llama/llama-3.1-8b-instruct']['provider']['order'],['CoreWeave'])

    def test_frozen_tampering_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);frozen=self.fixture(root)
            (frozen/'development.jsonl').write_text('changed')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):e.plan(root/'run',frozen)

    def test_branches_do_not_mutate_checkpoint(self):
        initial={'messages':[{'role':'user','content':'Question'}],
                 'assistant_message':{'role':'assistant','content':'Answer'}}
        settings=e.protocol()
        b=e.branch_messages({},initial,'B',settings)
        s=e.branch_messages({},initial,'S',settings)
        self.assertEqual(b[:-1],s[:-1]);self.assertEqual(len(initial['messages']),1)
        b[0]['content']='mutated';self.assertEqual(initial['messages'][0]['content'],'Question')
