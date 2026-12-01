import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch

import learning_agents as drivers


class DriverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.workspace = Path(self.temp.name)

    def test_tools_deny_escape_and_symlinks(self):
        for name in ('../outside', '/tmp/outside', 'a\\..\\outside'):
            with self.assertRaises(ValueError):
                drivers.file_tool(self.workspace, 'write_file', {'path': name, 'content': 'bad'})
        if os.name != 'nt':
            (self.workspace / 'link').symlink_to(self.workspace.parent, target_is_directory=True)
            with self.assertRaises(ValueError):
                drivers.file_tool(self.workspace, 'read_file', {'path': 'link/outside'})

    def test_tool_reads_and_writes_actual_files(self):
        drivers.file_tool(self.workspace, 'write_file', {'path': 'nested/a.txt', 'content': 'hello'})
        self.assertEqual(drivers.file_tool(self.workspace, 'read_file', {'path': 'nested/a.txt'}), 'hello')
        self.assertIn('nested/a.txt', drivers.file_tool(self.workspace, 'list_files', {}))

    def test_endpoint_rejects_remote_http_and_credentials(self):
        for url in ('http://example.com/v1', 'https://secret@example.com/v1', 'https://example.com/v1?key=secret'):
            result = drivers.execute({'driver': 'openai', 'model': 'test', 'base_url': url}, self.workspace, 'test', time.monotonic() + 1, 2)
            self.assertFalse(result['success'])
            self.assertNotIn('secret', result.get('error', ''))

    def serve(self, responses):
        received = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def do_POST(self):
                received.append(json.loads(self.rfile.read(int(self.headers['Content-Length']))))
                body = json.dumps(responses.pop(0)).encode()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)
        server = HTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f'http://127.0.0.1:{server.server_port}/v1', received

    def test_real_tool_roundtrip(self):
        url, received = self.serve([
            {'choices': [{'finish_reason': 'tool_calls', 'message': {'role': 'assistant', 'content': None, 'tool_calls': [{'id': 'call1', 'type': 'function', 'function': {'name': 'write_file', 'arguments': '{"path":"answer.txt","content":"4"}'}}]}}]},
            {'choices': [{'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': 'Done'}}], 'usage': {'total_tokens': 12}},
        ])
        result = drivers.execute({'driver': 'openai', 'model': 'test', 'base_url': url}, self.workspace, 'Write 4', time.monotonic() + 5, 3)
        self.assertTrue(result['success'], result)
        self.assertTrue(result['exportable'])
        self.assertEqual((self.workspace / 'answer.txt').read_text(), '4')
        self.assertEqual(received[1]['messages'][-1]['role'], 'tool')
        self.assertEqual(result['usage']['total_tokens'], 12)

    def test_turn_limit_preserves_failure(self):
        url, _ = self.serve([{'choices': [{'message': {'role': 'assistant', 'tool_calls': [{'id': 'c', 'type': 'function', 'function': {'name': 'list_files', 'arguments': '{}'}}]}, 'finish_reason': 'tool_calls'}]}])
        result = drivers.execute({'driver': 'openai', 'model': 'test', 'base_url': url}, self.workspace, 'test', time.monotonic() + 5, 1)
        self.assertFalse(result['success'])
        self.assertEqual(result['stop_reason'], 'max_turns')

    def test_expired_deadline_does_not_launch(self):
        with patch('learning_agents.subprocess.Popen') as launch:
            result = drivers.execute({'driver': 'codex', 'model': 'test'}, self.workspace, 'test', time.monotonic() - 1, 2)
        launch.assert_not_called()
        self.assertFalse(result['success'])

    def test_cli_keeps_sandbox_and_model(self):
        with patch('learning_agents.shutil.which', return_value='/bin/codex'):
            argv = drivers.cli_command({'driver': 'codex', 'model': 'exact-model'}, self.workspace, 'test', 3)
        self.assertIn('workspace-write', argv)
        self.assertEqual(argv[argv.index('--model') + 1], 'exact-model')
        self.assertNotIn('--dangerously-bypass-approvals-and-sandbox', argv)

    def test_cli_makes_actual_edits_without_fabricated_export(self):
        argv = [sys.executable, '-c', 'from pathlib import Path; Path("answer.txt").write_text("4")']
        with patch('learning_agents.cli_command', return_value=argv), patch('learning_agents.shutil.which', return_value=None):
            result = drivers.execute({'driver': 'codex', 'model': 'test'}, self.workspace, 'test', time.monotonic() + 5, 2)
        self.assertTrue(result['success'], result)
        self.assertFalse(result['exportable'])
        self.assertEqual(result['messages'], [])
        self.assertEqual((self.workspace / 'answer.txt').read_text(), '4')

    def test_cli_structured_failure_with_zero_exit_is_failure(self):
        argv = [sys.executable, '-c', 'print(\'{"is_error":true,"subtype":"error_max_turns"}\')']
        with patch('learning_agents.cli_command', return_value=argv), patch('learning_agents.shutil.which', return_value=None):
            result = drivers.execute({'driver': 'claude', 'model': 'test'}, self.workspace, 'test', time.monotonic() + 5, 2)
        self.assertFalse(result['success'])

    def test_cli_timeout_stops_process(self):
        argv = [sys.executable, '-c', 'import time; time.sleep(10)']
        with patch('learning_agents.cli_command', return_value=argv), patch('learning_agents.shutil.which', return_value=None):
            result = drivers.execute({'driver': 'codex', 'model': 'test'}, self.workspace, 'test', time.monotonic() + 0.1, 2)
        self.assertEqual(result['stop_reason'], 'timeout')

    def test_secret_echo_is_redacted(self):
        url, _ = self.serve([{'choices': [{'message': {'content': 'test-secret'}, 'finish_reason': 'stop'}]}])
        with patch.dict(os.environ, {'AI_TEST_KEY': 'test-secret'}):
            result = drivers.execute({'driver': 'openai', 'model': 'test', 'base_url': url, 'api_key_env': 'AI_TEST_KEY'}, self.workspace, 'test-secret', time.monotonic() + 5, 2)
        self.assertNotIn('test-secret', json.dumps(result))

    def test_large_file_rejected(self):
        with self.assertRaises(ValueError):
            drivers.file_tool(self.workspace, 'write_file', {'path': 'large.txt', 'content': 'a' * (drivers.FILE_LIMIT + 1)})

    def test_managed_windows_shim_resolves_without_shell(self):
        node = self.workspace / 'node.exe'
        entry = self.workspace / 'cli.js'
        node.touch()
        entry.touch()
        shim = self.workspace / 'codex.cmd'
        shim.write_text(f'@echo off\n"{node}" "{entry}" %*\nexit /b %errorlevel%\n')
        self.assertEqual(drivers._cli_prefix(shim), [str(node), str(entry)])

    def test_npm_windows_shim_resolves_without_shell(self):
        node = self.workspace / 'node.exe'
        entry = self.workspace / 'node_modules/pkg/cli.js'
        node.touch()
        entry.parent.mkdir(parents=True)
        entry.touch()
        shim = self.workspace / 'codex.cmd'
        shim.write_text('endLocal & "%_prog%" "%dp0%\\node_modules\\pkg\\cli.js" %*\n')
        self.assertEqual(drivers._cli_prefix(shim), [str(node), str(entry)])

    def test_stalled_transport_returns_by_deadline_without_late_tools(self):
        released = threading.Event()
        response_done = threading.Event()
        class Response:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                response_done.set()
            def read(self, limit):
                released.wait(2)
                return json.dumps({'choices': [{'finish_reason': 'tool_calls', 'message': {
                    'tool_calls': [{'id': 'late', 'type': 'function', 'function': {
                        'name': 'write_file', 'arguments': '{"path":"late.txt","content":"bad"}'}}]}}]}).encode()
        class Opener:
            def open(self, *args, **kwargs):
                return Response()
        started = time.monotonic()
        with patch('learning_agents.build_opener', return_value=Opener()):
            result = drivers.execute({'driver': 'openai', 'model': 'test', 'base_url': 'http://localhost/v1'},
                                     self.workspace, 'test', started + 0.05, 2)
        self.assertLess(time.monotonic() - started, 0.5)
        self.assertEqual(result['stop_reason'], 'timeout')
        released.set()
        self.assertTrue(response_done.wait(1))
        self.assertFalse((self.workspace / 'late.txt').exists())
        self.assertEqual(result['messages'], [{'role': 'user', 'content': 'test'}])


if __name__ == '__main__':
    unittest.main()
