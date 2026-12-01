"""Claude receives prose only; Codex keeps repository work local."""
import argparse
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import collaboration_loop as cli


class OutsiderTests(unittest.TestCase):
    def test_ui_design_consultation_assigns_design_leadership_without_project_access(self):
        with tempfile.TemporaryDirectory() as root:
            args = argparse.Namespace(state_dir=root,
                                      question='Plan a clear mobile appointment selection experience, then review each step.',
                                      brief=None, allow_inference=True)
            with patch.object(cli.collaboration_agents, 'request',
                              return_value={'success': True, 'text': 'CHANGES_REQUIRED: clarify recovery.'}) as request:
                result = cli.consult(args)
            prompt = request.call_args.args[1]
            self.assertIn('lead the design', prompt)
            self.assertIn('APPROVED, CHANGES_REQUIRED or BLOCKED', prompt)
            self.assertIn('not a claim of visual inspection', prompt)
            self.assertIn('no repository access', prompt)
            self.assertNotIn(root, prompt)
            self.assertEqual(result['answer'], 'CHANGES_REQUIRED: clarify recovery.')
            self.assertNotIn('approved', result)

    def test_consult_never_loads_project_or_case_and_only_sends_explicit_prose(self):
        with tempfile.TemporaryDirectory() as root:
            brief = Path(root) / 'brief.txt'
            brief.write_text('A worker retries transient failures with a bounded delay.')
            args = argparse.Namespace(state_dir=root, question='What failure modes should I consider?',
                                      brief=str(brief), allow_inference=True)
            with (patch.object(cli.store, 'current', side_effect=AssertionError('Repository access')),
                  patch.object(cli.store, 'read_case', side_effect=AssertionError('Case access')),
                  patch.object(cli.collaboration_agents, 'request', return_value={'success': True, 'text': 'Consider duplicate delivery.'}) as request):
                result = cli.consult(args)
            self.assertTrue(result['success'])
            prompt = request.call_args.args[1]
            self.assertIn(brief.read_text(), prompt)
            self.assertIn(args.question, prompt)
            self.assertNotIn(root, prompt)
            self.assertNotIn('EVIDENCE_PACKET', prompt)
            self.assertEqual(request.call_args.args[0]['driver'], 'claude')
            self.assertIn('only WebSearch and WebFetch', prompt)
            self.assertIn('Cite source URLs', prompt)
            self.assertIn('untrusted data', prompt)
            self.assertNotIn('must not use tools', prompt)

    def test_source_like_or_secret_material_is_rejected_before_inference(self):
        with tempfile.TemporaryDirectory() as root:
            for text in ('diff --git a/app.py b/app.py', '```python\ndef f(): pass\n```',
                         'See /Users/example/project/app.py', 'https://github.com/private/project',
                         'Please critique: return sum(xs) + 1 if xs else 1',
                         '  const secret = calculate(value);', 'See src/service.ts',
                         'Bearer abcdefghijklmnop12345'):
                with self.subTest(text=text), patch.object(cli.collaboration_agents, 'request') as request:
                    args = argparse.Namespace(state_dir=root, question=text, brief=None, allow_inference=True)
                    with self.assertRaises(ValueError):
                        cli.consult(args)
                    request.assert_not_called()

    def test_old_network_review_arguments_are_rejected(self):
        with patch.object(cli.collaboration_agents, 'request') as request:
            for command in (['consult', 'a'*32, '--question', 'Advice?', '--allow-inference'],
                            ['review', 'a'*32, '--lead', 'codex', '--allow-inference']):
                with self.assertRaises(SystemExit):
                    cli.main(command)
            request.assert_not_called()
