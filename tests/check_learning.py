"""Exercise an installed ai-learn against a local mock tool-calling endpoint."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading


def check(home):
    script = home / '.local/share/ai-setup/learning/learning_loop.py'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def do_POST(self):
            assert self.path == '/v1/chat/completions'
            body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            if body['messages'][-1]['role'] == 'tool':
                choice = {'message': {'role': 'assistant', 'content': 'Done'}, 'finish_reason': 'stop'}
            else:
                choice = {'message': {'role': 'assistant', 'content': None, 'tool_calls': [
                    {'id': 'fixture-write', 'type': 'function', 'function': {'name': 'write_file',
                     'arguments': json.dumps({'path': 'answer.txt', 'content': '4'})}}]}, 'finish_reason': 'tool_calls'}
            data = json.dumps({'choices': [choice], 'usage': {'total_tokens': 10}}).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    def command(*args):
        completed = subprocess.run([sys.executable, str(script), *map(str, args)],
                                   capture_output=True, text=True, timeout=30)
        if completed.returncode:
            raise AssertionError(completed.stderr)
        return json.loads(completed.stdout)

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with tempfile.TemporaryDirectory(prefix='learning smoke ') as temporary:
            root = Path(temporary)
            profile = root / 'profile.json'
            profile.write_text(json.dumps({'driver': 'openai', 'model': 'mock-tools',
                'artifact': 'synthetic-no-weights', 'revision': 'fixture-v1', 'quantization': 'none',
                'context_window': 8192, 'base_url': f'http://127.0.0.1:{server.server_port}/v1'}))
            common = ['run', '--profile', profile, '--case', 'irrelevant', '--state-dir', root / 'runs',
                      '--attempts', '1', '--timeout', '15', '--max-turns', '3',
                      '--context-label', 'mock-fixture-v1', '--allow-execution']
            baseline = command(*common, '--split', 'validation')['runs'][0]
            candidate = command(*common, '--split', 'validation')['runs'][0]
            report = command('compare', '--baseline', baseline, '--candidate', candidate)
            assert [row['score'] for row in report['ranking']] == [100, 100]
            train = command(*common, '--split', 'train')['runs'][0]
            command('review', train, '--reviewer', 'Synthetic smoke reviewer', '--note',
                    'Generated mock fixture only; no real project or model data', '--approve', '--shareable')
            result = command('export', train, '--output', root / 'dataset.jsonl')
            row = json.loads(Path(result['dataset']).read_text())
            assert any(message['role'] == 'tool' for message in row['messages'])
            assert row['tools'][2]['function']['name'] == 'write_file'
            assert json.loads(Path(train).read_text())['artifacts']['answer.txt'] == '4'
            assert result['examples'] == 1
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    print('PASS: installed mock tool loop, actual artifact, matched comparison, review and dataset export; no real model evaluated')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home())
    home = parser.parse_args().home.resolve()
    check(home)
    subprocess.run([sys.executable, str(Path(__file__).with_name('check_collaboration.py')),
                    '--home', str(home)], check=True, timeout=60)
