"""Learning gates test observable evidence, never a model's claims."""
import argparse
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import learning_loop as learning


PROFILE = {'driver': 'openai', 'model': 'fixture', 'artifact': 'fixture-weights',
           'revision': 'sha-test', 'quantization': 'fp16', 'context_window': 8192,
           'base_url': 'http://127.0.0.1:9999/v1', 'api_key_env': 'LEARNING_TEST_SECRET'}


class LearningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.profile = self.root / 'profile.json'
        learning.save(self.profile, PROFILE)

    def args(self, **overrides):
        values = dict(profile=self.profile, case='irrelevant', split='train', attempts=2,
                      max_turns=4, timeout=20, repetitions=1, allow_execution=True,
                      state_dir=self.root / 'state', context_label='fixture-v1')
        values.update(overrides)
        return argparse.Namespace(**values)

    def execute(self, profile, workspace, prompt, deadline, max_turns):
        (workspace / 'answer.txt').write_text('4')
        return {'success': True, 'exportable': True, 'stop_reason': 'stop',
                'messages': [{'role': 'user', 'content': prompt},
                             {'role': 'assistant', 'content': 'Completed fixture.'}]}

    def record(self, **overrides):
        with patch.object(learning.learning_agents, 'execute', side_effect=self.execute):
            return Path(learning.run(self.args(**overrides))['runs'][0])

    def approve(self, path):
        return learning.review(argparse.Namespace(run=path, approve=True, shareable=True,
                               reviewer='Fixture reviewer', note='Checked source, messages, licensing and sensitive data'))

    def test_actual_artifact_required_and_repair_is_bounded(self):
        def claim(*args):
            return {'success': True, 'messages': [], 'stop_reason': 'stop'}
        with patch.object(learning.learning_agents, 'execute', side_effect=claim) as execute:
            path = learning.run(self.args())['runs'][0]
        record = learning.load(path)
        self.assertFalse(record['passed'])
        self.assertEqual(execute.call_count, 2)
        self.assertEqual(len(record['attempts']), 2)
        self.assertIn('did not pass', execute.call_args.args[2])

    def test_execution_failure_cannot_pass_using_valid_artifact(self):
        def fail(*args):
            result = self.execute(*args)
            result['success'] = False
            return result
        with patch.object(learning.learning_agents, 'execute', side_effect=fail):
            record = learning.load(learning.run(self.args())['runs'][0])
        self.assertFalse(record['passed'])

    def test_review_export_and_edit_invalidates_approval(self):
        path = self.record()
        self.assertEqual(learning.load(path)['artifacts']['answer.txt'], '4')
        self.approve(path)
        args = argparse.Namespace(runs=[path], output=self.root / 'training.jsonl')
        result = learning.export(args)
        self.assertEqual(result['examples'], 1)
        self.assertEqual(json.loads(Path(result['dataset']).read_text())['messages'][0]['role'], 'user')
        self.assertTrue(Path(result['manifest']).is_file())
        with self.assertRaises(ValueError):
            learning.export(args)
        record = learning.load(path)
        record['artifacts']['answer.txt'] = 'edited'
        path.write_text(json.dumps(record))
        args.output = self.root / 'other.jsonl'
        with self.assertRaisesRegex(ValueError, 'stale'):
            learning.export(args)
        self.assertFalse(args.output.exists())

    def test_holdout_and_opaque_cli_trace_cannot_be_exported(self):
        for split in ('validation', 'holdout'):
            path = self.record(split=split)
            self.approve(path)
            with self.assertRaisesRegex(ValueError, 'training-split'):
                learning.export(argparse.Namespace(runs=[path], output=self.root / 'bad.jsonl'))
        path = self.record()
        record = learning.load(path)
        record['attempts'][0]['execution']['exportable'] = False
        path.write_text(json.dumps(record))
        self.approve(path)
        with self.assertRaisesRegex(ValueError, 'portable'):
            learning.export(argparse.Namespace(runs=[path], output=self.root / 'bad.jsonl'))

    def test_comparison_scores_failures_and_sorts(self):
        baseline = self.record(split='validation')
        candidate = self.record(split='validation')
        record = learning.load(baseline)
        record['passed'] = False
        baseline.write_text(json.dumps(record))
        args = argparse.Namespace(baseline=[baseline], candidate=[candidate])
        report = learning.compare(args)
        self.assertEqual([r['score'] for r in report['ranking']], [100, 0])
        self.assertEqual(report['ranking'][0]['role'], 'candidate')
        self.assertFalse(report['automatic_promotion'])
        report = learning.compare(argparse.Namespace(baseline=[candidate], candidate=[baseline]))
        self.assertEqual(report['regressions'], ['irrelevant:0'])
        record['protocol']['attempts'] += 1
        record['protocol_hash'] = learning.digest(record['protocol'])
        baseline.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, 'identical'):
            learning.compare(args)

    def test_missing_cases_duplicates_and_training_comparisons_rejected(self):
        path = self.record(split='validation')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            learning.compare(argparse.Namespace(baseline=[path, path], candidate=[path]))
        other = self.record(split='validation', case='recall')
        with self.assertRaisesRegex(ValueError, 'matching'):
            learning.compare(argparse.Namespace(baseline=[path, other], candidate=[path]))
        train = self.record()
        with self.assertRaisesRegex(ValueError, 'validation or holdout'):
            learning.compare(argparse.Namespace(baseline=[train], candidate=[train]))

    def test_explicit_authorization_bounds_and_secret_redaction(self):
        for change in ({'allow_execution': False}, {'attempts': 0}, {'max_turns': 51}, {'timeout': 901}):
            with self.assertRaises(ValueError):
                learning.run(self.args(**change))
        self.assertEqual(learning.sanitize({'x': 'Bearer abc.def', 'y': 'secret'}, ['secret']),
                         {'x': 'Bearer [REDACTED]', 'y': '[REDACTED]'})
        for field in learning.IDENTITY:
            bad = copy.deepcopy(PROFILE)
            del bad[field]
            with self.assertRaises(ValueError):
                learning.validate_profile(bad)
        with self.assertRaises(ValueError):
            learning.validate_profile(dict(PROFILE, api_key='never-store'))
        for change in ({'api_key_env': []}, {'context_window': True}, {'max_tokens': -1},
                       {'model': 'REPLACE_WITH_MODEL'}, {'revision': ['invalid']},
                       {'base_url': 'https://user:secret@example.com/v1'}):
            with self.assertRaises(ValueError):
                learning.validate_profile(dict(PROFILE, **change))


if __name__ == '__main__':
    unittest.main()
