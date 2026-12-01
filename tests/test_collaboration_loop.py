"""A second opinion is not verified evidence: enforce the full quality workflow."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import collaboration_loop as cli
import collaboration_store as store


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.project = self.root / 'project'; self.project.mkdir()
        (self.project / 'app.py').write_text('def total(xs): return sum(xs) + 1\n')
        self.requirements = self.root / 'requirements.txt'
        self.requirements.write_text('Return the sum including empty inputs.')
        self.state = self.root / 'private'
        result = self.call('prepare', project=str(self.project), requirements=str(self.requirements),
                           files=['app.py'], evidence=None)
        self.case = result['case']

    def call(self, action, **kwargs):
        return getattr(cli, action)(argparse.Namespace(state_dir=str(self.state), **kwargs))

    def review(self, answer=None):
        answer = answer or {'summary': 'Wrong empty input', 'findings': [
            {'severity': 'high', 'file': 'app.py', 'line': 1, 'problem': 'Empty input returns 1',
             'evidence': 'sum(xs) + 1', 'suggestion': 'Remove the offset'}]}
        path = self.root / 'codex-findings.json'
        path.write_text(json.dumps(answer))
        with patch.object(cli.collaboration_agents, 'request') as request:
            result = self.call('review', case=self.case, findings=str(path))
        request.assert_not_called()
        return result

    def verify(self, success=True):
        return self.call('verify', case=self.case, command=[sys.executable, '-c',
                         'import sys;sys.exit(' + ('0' if success else '1') + ')'], timeout=15)

    def resolve(self):
        data = store.read_case(self.state, self.case)
        path = self.root / 'resolutions.json'
        path.write_text(json.dumps([{'id': f['id'], 'disposition': 'fixed',
                                    'note': 'Removed offset; empty and negative input check passed'}
                                   for r in data['reviews'] for f in r.get('findings', [])]))
        return self.call('resolve', case=self.case, resolutions=str(path))

    def lesson(self):
        path = self.root / 'lesson.json'
        path.write_text(json.dumps({'title': 'Check empty aggregates', 'cause': 'Offset added to sum',
            'correction': 'Use additive identity zero', 'applicability': 'Numeric aggregation',
            'prevention': 'Test empty and negative inputs', 'tags': ['aggregation']}))
        return self.call('learn', case=self.case, lesson=str(path), reviewer='test reviewer',
                         approve=True, supersedes=None)

    def test_two_rounds_count_failures_and_refuse_recursive_same_provider(self):
        self.review(); self.review()
        with self.assertRaisesRegex(ValueError, 'two'):
            self.review()
        config = store.config(self.state)
        config['routes']['codex'] = 'codex'
        store.write(self.state / 'config.json', config)
        with self.assertRaisesRegex(ValueError, 'different'):
            self.call('consult', allow_inference=True, question='Alternative?', brief=None)

    def test_failures_are_retained_and_never_clean_reviews(self):
        with patch.object(cli.collaboration_agents, 'request', return_value={'success': False, 'error': 'timeout'}):
            result = self.call('consult', question='Consider alternatives?', brief=None, allow_inference=True)
        self.assertFalse(result['success'])
        self.assertEqual(store.read(result['evidence_path'])['status'], 'failed')
        self.assertEqual(len(store.read_case(self.state, self.case)['reviews']), 0)
        self.verify(); self.resolve()
        with self.assertRaises(ValueError):
            self.lesson()

    def test_oversized_provider_output_is_rejected_without_bloating_case(self):
        with patch.object(cli.collaboration_agents, 'request', return_value={'success': True, 'text': 'x' * 65537}):
            result = self.call('consult', question='Consider alternatives?', brief=None, allow_inference=True)
        self.assertFalse(result['success'])
        self.assertLess(Path(result['evidence_path']).stat().st_size, 20000)

    def test_full_review_fix_verify_resolve_retain_recall_export(self):
        self.review()
        (self.project / 'app.py').write_text('def total(xs): return sum(xs)\n')
        with self.assertRaises(ValueError):
            self.lesson()
        self.assertTrue(self.verify()['passed'])
        self.resolve()
        result = self.lesson()
        self.assertEqual(self.lesson()['lesson'], result['lesson'])
        recalled = self.call('recall', query='aggregation')
        self.assertEqual(recalled['lessons'][0]['id'], result['lesson'])
        target = self.root / 'publish.json'
        with self.assertRaises(ValueError):
            self.call('export', lesson=result['lesson'], output=str(target), shareable=False)
        self.call('export', lesson=result['lesson'], output=str(target), shareable=True)
        packet = json.loads(target.read_text())
        self.assertIn('source', packet)
        self.assertNotIn('raw_transcript', packet)
        self.assertFalse(packet['published'])

    def test_stale_or_failed_checks_block_lessons(self):
        self.review(); self.verify(False); self.resolve()
        with self.assertRaises(ValueError):
            self.lesson()
        self.verify(); self.resolve()
        (self.project / 'app.py').write_text('changed again')
        with self.assertRaisesRegex(ValueError, 'changed|stale'):
            self.lesson()

    def test_explicit_inference_and_unknown_finding_resolution(self):
        with self.assertRaisesRegex(ValueError, 'allow-inference'):
            self.call('consult', question='Consider alternatives?', brief=None, allow_inference=False)
        self.review()
        path = self.root / 'bad.json'; path.write_text('[]')
        with self.assertRaisesRegex(ValueError, 'every'):
            self.call('resolve', case=self.case, resolutions=str(path))

    def test_pre_review_checks_cannot_certify_a_new_review(self):
        self.verify()
        self.review()
        self.resolve()
        with self.assertRaises(ValueError):
            self.lesson()

    def test_clean_review_needs_no_artificial_resolution_file(self):
        self.review({'summary': 'No supported defects', 'findings': []})
        self.verify()
        self.assertIn('lesson', self.lesson())

    def test_clean_second_review_does_not_discard_previous_findings(self):
        self.review()
        self.review({'summary': 'No new defects', 'findings': []})
        self.verify()
        with self.assertRaises(ValueError):
            self.lesson()
        self.resolve()
        self.assertIn('lesson', self.lesson())

    def test_failed_command_start_invalidates_prior_success(self):
        self.review(); self.verify(); self.resolve()
        result = self.call('verify', case=self.case, command=['ai-setup-not-a-command-12345'], timeout=5)
        self.assertFalse(result['passed'])
        self.resolve()
        with self.assertRaises(ValueError):
            self.lesson()

    def test_preparation_rejects_secrets_and_escaping_paths(self):
        (self.project / '.env').write_text('PRIVATE=secret')
        for files in (['.env'], ['../requirements.txt']):
            with self.assertRaises(ValueError):
                self.call('prepare', project=str(self.project), requirements=str(self.requirements), files=files, evidence=None)


if __name__ == '__main__':
    unittest.main()
