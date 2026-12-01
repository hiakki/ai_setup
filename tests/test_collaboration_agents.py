"""Cross-provider review produces text, never executes model-supplied tools."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch

import collaboration_agents as agents


class CollaborationAgentTests(unittest.TestCase):
    def serve(self, response):
        received = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args):
                pass
            def do_POST(self):
                received.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
        server = HTTPServer(('127.0.0.1', 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return {'driver': 'openai', 'model': 'fixture', 'base_url': f'http://127.0.0.1:{server.server_port}/v1'}, received

    def test_http_text_only_and_usage(self):
        profile, received = self.serve({'model': 'fixture-revision', 'choices': [
            {'message': {'content': '{"findings":[]}'}, 'finish_reason': 'stop'}], 'usage': {'total_tokens': 8}})
        result = agents.request(profile, 'review selected source', 3)
        self.assertTrue(result['success'], result)
        self.assertEqual(result['text'], '{"findings":[]}')
        self.assertNotIn('tools', received[0])
        self.assertEqual(result['model'], 'fixture-revision')
        self.assertEqual(result['usage']['total_tokens'], 8)

    def test_http_tool_call_refused_and_not_executed(self):
        profile, _ = self.serve({'choices': [{'message': {'content': None, 'tool_calls': [
            {'function': {'name': 'write_file', 'arguments': '{}'}}]}, 'finish_reason': 'tool_calls'}]})
        result = agents.request(profile, 'review', 3)
        self.assertFalse(result['success'])
        self.assertFalse(result['text'])

    def test_invalid_profile_and_unbounded_input_rejected_before_launch(self):
        for profile in ({'driver': 'unknown'}, {'driver': 'openai', 'model': 'x', 'base_url': 'http://remote/v1'},
                        {'driver': 'claude', 'api_key': 'secret'}, {'driver': 'openai', 'api_key_env': []}):
            with patch.object(agents, '_process') as process:
                result = agents.request(profile, 'review', 2)
                self.assertFalse(result['success'])
                process.assert_not_called()
        self.assertFalse(agents.request({'driver': 'claude'}, 'x' * (agents.INPUT_LIMIT + 1), 2)['success'])
        self.assertFalse(agents.request({'driver': 'claude'}, 'x', 901)['success'])

    def test_codex_requires_complete_turn_and_uses_only_final_agent_text(self):
        raw = '\n'.join(json.dumps(event) for event in [
            {'type': 'item.completed', 'item': {'type': 'command_execution', 'aggregated_output': 'not response'}},
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'Findings'}},
            {'type': 'turn.completed', 'usage': {'input_tokens': 2}}])
        result = agents._parse_cli('codex', raw)
        self.assertEqual(result['text'], 'Findings')
        self.assertTrue(result['success'])
        self.assertFalse(agents._parse_cli('codex', raw.replace('turn.completed', 'turn.failed'))['success'])
        self.assertFalse(agents._parse_cli('codex', '{"type":"item.completed","item":{"type":"agent_message","text":"partial"}}')['success'])

    def test_claude_result_error_cannot_be_success(self):
        self.assertTrue(agents._parse_cli('claude', '{"type":"result","subtype":"success","is_error":false,"result":"ok"}')['success'])
        self.assertFalse(agents._parse_cli('claude', '{"type":"result","is_error":true,"result":"bad"}')['success'])

    def test_web_stream_records_calls_and_errors_without_retaining_page_content(self):
        raw = '\n'.join(json.dumps(event) for event in [
            {'type': 'system', 'subtype': 'init', 'tools': ['WebSearch', 'WebFetch']},
            {'type': 'assistant', 'message': {'content': [
                {'type': 'tool_use', 'name': 'WebSearch', 'input': {'query': 'private-sentinel'}},
                {'type': 'tool_use', 'name': 'WebFetch', 'input': {'url': 'https://example.com'}}]}},
            {'type': 'user', 'message': {'content': [
                {'type': 'tool_result', 'is_error': True, 'content': 'private-page-body'}]}},
            {'type': 'result', 'subtype': 'success', 'result': 'Search worked; fetching failed.'}])
        result = agents._parse_cli('claude', raw)
        self.assertTrue(result['success'])
        self.assertEqual(result['available_tools'], ['WebSearch', 'WebFetch'])
        self.assertEqual(result['tool_calls'], {'WebSearch': 1, 'WebFetch': 1})
        self.assertEqual(result['tool_errors'], 1)
        self.assertNotIn('private-sentinel', json.dumps(result))
        self.assertNotIn('private-page-body', json.dumps(result))
        self.assertFalse(agents._parse_cli('claude', raw.replace('"subtype": "success"',
                                                             '"subtype": "error_max_turns"'))['success'])

    def test_claude_billing_error_is_actionable_without_exposing_provider_body(self):
        raw = json.dumps({'type': 'result', 'subtype': 'success', 'is_error': True,
                          'api_error_status': 400, 'result': 'Credit balance is too low; sensitive-provider-detail'})
        result = agents._parse_cli('claude', raw)
        self.assertFalse(result['success'])
        self.assertEqual(result['text'], '')
        self.assertEqual(result['error'], 'Claude request failed: insufficient provider credits (HTTP 400)')
        self.assertNotIn('sensitive-provider-detail', json.dumps(result))
        with patch.object(agents.shutil, 'which', return_value=sys.executable), \
                patch.object(agents, '_process', side_effect=[
                    (0, '--safe-mode --tools --strict-mcp-config --no-session-persistence'),
                    (0, 'fixture-cli'), (1, raw)]):
            result = agents.request({'driver': 'claude', 'auth_mode': 'api'}, 'review', 3)
        self.assertIn('insufficient provider credits', result['error'])

    def test_process_stdin_is_not_argv_and_output_is_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = agents._process([sys.executable, '-c', 'import sys; print(sys.stdin.read())'],
                                     Path(tmp), 'private input', time.monotonic() + 3)
            self.assertEqual(result[1].strip(), 'private input')
            with self.assertRaises(TimeoutError):
                agents._process([sys.executable, '-c', 'import time; time.sleep(5)'], Path(tmp), '', time.monotonic() + .1)
            with self.assertRaises(ValueError):
                agents._process([sys.executable, '-c', 'print("x"*1100000)'], Path(tmp), '', time.monotonic() + 3)

    def test_native_controls_and_model_selection(self):
        with patch.object(agents, '_codex_model', return_value='configured-model'):
            argv = agents._command({'driver': 'codex'}, ['codex'], Path('/temporary'))
        self.assertIn('--ignore-user-config', argv)
        self.assertIn('read-only', argv)
        self.assertIn('configured-model', argv)
        self.assertIn('shell_tool', argv)
        self.assertEqual(argv[-1], '-')
        argv = agents._command({'driver': 'claude', 'model': 'fable'}, ['claude'], Path('/temporary'))
        self.assertEqual(argv[argv.index('--tools') + 1], 'WebSearch,WebFetch')
        self.assertEqual(argv[argv.index('--allowedTools') + 1], 'WebSearch,WebFetch')
        self.assertEqual(argv[argv.index('--max-turns') + 1], '8')
        self.assertIn('dontAsk', argv)
        self.assertIn('--strict-mcp-config', argv)
        self.assertIn('--safe-mode', argv)
        self.assertIn('fable', argv)

    def test_http_secret_echo_redacted(self):
        profile, _ = self.serve({'choices': [{'message': {'content': 'secret-fixture'}, 'finish_reason': 'stop'}]})
        profile['api_key_env'] = 'COLLAB_TEST_KEY'
        with patch.dict(os.environ, {'COLLAB_TEST_KEY': 'secret-fixture'}):
            result = agents.request(profile, 'review', 3)
        self.assertNotIn('secret-fixture', json.dumps(result))

    def test_fake_cli_end_to_end_stdin_and_temporary_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / 'fake client.py'
            script.write_text('import json,sys,pathlib\n'
                'if "--help" in sys.argv:\n'
                ' print("--safe-mode --tools --strict-mcp-config --no-session-persistence")\n'
                'elif "--version" in sys.argv:\n'
                ' print("fixture-cli 1.0")\n'
                'elif "auth" in sys.argv:\n'
                ' print(json.dumps({"loggedIn":True,"authMethod":"claude.ai"}))\n'
                'else:\n'
                ' assert "private prompt" not in sys.argv\n'
                ' assert sys.stdin.read() == "private prompt"\n'
                ' assert not list(pathlib.Path.cwd().iterdir())\n'
                ' print(json.dumps({"type":"result","subtype":"success","result":"review done","modelUsage":{"fixture-model":{}}}))\n')
            with patch.object(agents.shutil, 'which', return_value=str(script)), \
                    patch.object(agents, '_cli_prefix', return_value=[sys.executable, str(script)]):
                result = agents.request({'driver': 'claude'}, 'private prompt', 3)
            self.assertTrue(result['success'], result)
            self.assertEqual(result['text'], 'review done')
            self.assertEqual(result['version'], 'fixture-cli 1.0')
            self.assertEqual(result['model'], 'fixture-model')

    def test_old_cli_does_not_infer_without_controls(self):
        with patch.object(agents.shutil, 'which', return_value=sys.executable), \
                patch.object(agents, '_process', return_value=(0, 'older help')) as process:
            result = agents.request({'driver': 'claude'}, 'review', 3)
        self.assertFalse(result['success'])
        self.assertIn('required isolation flags', result['error'])
        self.assertEqual(process.call_count, 1)

    def test_custom_codex_provider_not_silently_changed(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / 'config.toml'
            config.write_text('model_provider="private-gateway"\nmodel="custom-model"\n')
            with patch.dict(os.environ, {'CODEX_HOME': tmp}):
                with self.assertRaisesRegex(ValueError, 'Custom Codex provider'):
                    agents._codex_model({})
            config.write_text('model="configured-model"\n')
            with patch.dict(os.environ, {'CODEX_HOME': tmp}):
                self.assertEqual(agents._codex_model({}), 'configured-model')
                self.assertEqual(agents._codex_model({'model': 'explicit-model'}), 'explicit-model')

    def test_pinned_claude_legacy_controls_without_safe_mode(self):
        help_text = '--tools --strict-mcp-config --no-session-persistence --setting-sources --settings'
        with patch.object(agents.shutil, 'which', return_value=sys.executable), \
                patch.object(agents, '_process', side_effect=[(0, help_text), (0, '2.1.83 (Claude Code)'),
                    (0, '{"loggedIn":true,"authMethod":"claude.ai"}'),
                    (0, '{"type":"result","subtype":"success","result":"review"}')]) as process:
            result = agents.request({'driver': 'claude'}, 'review', 3)
        self.assertTrue(result['success'], result)
        argv = process.call_args_list[-1].args[0]
        self.assertNotIn('--safe-mode', argv)
        self.assertEqual(argv[argv.index('--tools') + 1], 'WebSearch,WebFetch')
        self.assertEqual(argv[argv.index('--setting-sources') + 1], '')
        self.assertEqual(json.loads(argv[argv.index('--settings') + 1]),
                         {'disableAllHooks': True, 'claudeMdExcludes': ['**'], 'enabledPlugins': {}})
        self.assertEqual(result['controls'], 'claude-2.1.83-web-only')
        with patch.object(agents.shutil, 'which', return_value=sys.executable), \
                patch.object(agents, '_process', side_effect=[(0, help_text), (0, '2.0.0')]) as process:
            result = agents.request({'driver': 'claude'}, 'review', 3)
        self.assertFalse(result['success'])
        self.assertEqual(process.call_count, 2)

    def test_claude_model_preference_only_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = Path(tmp) / 'settings.json'
            settings.write_text(json.dumps({'model': 'user-model', 'hooks': {'secret': 'never-forward'},
                                            'enabledPlugins': {'custom': True}}))
            original = settings.read_bytes()
            with patch.dict(os.environ, {'CLAUDE_CONFIG_DIR': tmp, 'ANTHROPIC_MODEL': ''}):
                self.assertEqual(agents._claude_model({}), 'user-model')
                argv = agents._command({'driver': 'claude'}, ['claude'], Path('/temporary'))
                self.assertEqual(argv[argv.index('--model') + 1], 'user-model')
                self.assertNotIn('never-forward', ' '.join(argv))
                self.assertIn('--safe-mode', argv)
            with patch.dict(os.environ, {'CLAUDE_CONFIG_DIR': tmp, 'ANTHROPIC_MODEL': 'environment-model'}):
                self.assertEqual(agents._claude_model({}), 'environment-model')
                self.assertEqual(agents._claude_model({'model': 'explicit-model'}), 'explicit-model')
            self.assertEqual(settings.read_bytes(), original)
            settings.write_text('{"model":["invalid"]}')
            with patch.dict(os.environ, {'CLAUDE_CONFIG_DIR': tmp, 'ANTHROPIC_MODEL': ''}):
                with self.assertRaisesRegex(ValueError, 'configured Claude model'):
                    agents._claude_model({})

    def test_http_deadline_failure_retains_no_partial_response(self):
        with patch.object(agents, '_request', side_effect=TimeoutError):
            result = agents.request({'driver': 'openai', 'model': 'test', 'base_url': 'http://127.0.0.1:1/v1'}, 'review', 1)
        self.assertFalse(result['success'])
        self.assertEqual(result['text'], '')
        self.assertIn('deadline', result['error'])


if __name__ == '__main__':
    unittest.main()
