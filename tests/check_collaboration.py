"""Installed real-project flow against a deterministic, local second-opinion server."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading


def check(home):
    script = home / '.local/share/ai-setup/learning/collaboration_loop.py'
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args):
            pass

        def do_POST(self):
            payload = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            assert self.path == '/v1/chat/completions'
            assert 'tools' not in payload
            prompt = payload['messages'][0]['content']
            assert 'outside adviser to Codex' in prompt
            assert 'app.py' not in prompt and 'sum(xs)' not in prompt
            assert 'EVIDENCE_PACKET' not in prompt and 'example app' not in prompt
            answer = 'Check empty inputs; verify with a real regression test.'
            raw = json.dumps({'model': 'mock-review', 'choices': [{'finish_reason': 'stop',
                'message': {'role': 'assistant', 'content': answer}}], 'usage': {'total_tokens': 20}}).encode()
            self.send_response(200)
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers(); self.wfile.write(raw)

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
    try:
        with tempfile.TemporaryDirectory(prefix='collaboration smoke ') as tmp:
            root = Path(tmp)
            project = root / 'example app'; project.mkdir()
            source = project / 'app.py'; source.write_text('def total(xs): return sum(xs) + 1\n')
            requirements = root / 'brief.txt'; requirements.write_text('Sum numbers correctly, including empty inputs.')
            state = root / 'private state'
            def command(*args):
                result = subprocess.run([sys.executable, str(script), '--state-dir', str(state), *map(str, args)],
                                        text=True, capture_output=True, timeout=30)
                if result.returncode:
                    raise AssertionError(result.stderr + result.stdout)
                return json.loads(result.stdout)
            command('configure', '--name', 'mock', '--driver', 'openai', '--model', 'mock-review',
                    '--base-url', f'http://127.0.0.1:{server.server_port}/v1', '--for-lead', 'codex')
            case = command('prepare', '--project', project, '--requirements', requirements, '--files', 'app.py')['case']
            assert command('consult', '--question', 'Which edge cases matter for numeric aggregation?', '--allow-inference')['success']
            findings = root / 'codex-findings.json'
            findings.write_text(json.dumps({'summary': 'Offset breaks empty sums', 'findings': [{
                'severity': 'high', 'file': 'app.py', 'line': 1, 'problem': 'Empty input returns 1',
                'evidence': 'sum(xs) + 1', 'suggestion': 'Remove the offset'}]}))
            reviewed = command('review', case, '--findings', findings)
            assert reviewed['success'] and reviewed['reviews']['findings'][0]['id'] == 'r1-f1'
            assert source.read_text().endswith('+ 1\n')  # reviewer never edits the app
            source.write_text('def total(xs): return sum(xs)\n')
            verified = command('verify', case, '--', sys.executable, '-c',
                'from app import total; assert total([])==0; assert total([-2,1])==-1')
            assert verified['passed']
            resolutions = root / 'resolutions.json'
            resolutions.write_text(json.dumps([{'id': 'r1-f1', 'disposition': 'fixed',
                'note': 'Removed offset; actual empty and negative input assertions passed.'}]))
            command('resolve', case, '--resolutions', resolutions)
            lesson = root / 'lesson.json'
            lesson.write_text(json.dumps({'title': 'Test additive identity', 'cause': 'Unnecessary offset',
                'correction': 'Return sum directly', 'applicability': 'Aggregation functions',
                'prevention': 'Check empty and negative inputs', 'tags': ['aggregation']}))
            learned = command('learn', case, '--lesson', lesson, '--reviewer', 'Synthetic smoke reviewer', '--approve')['lesson']
            assert command('recall', 'aggregation')['lessons'][0]['id'] == learned
            packet = root / 'publish.json'
            assert not command('export', learned, '--output', packet, '--shareable')['published']
            assert not json.loads(packet.read_text())['published']
            assert not (project / '.ai-local').exists()
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=5)
    print('PASS: prose-only consultation, Codex local review, actual regression check and lesson recall/export; no source sent to mock provider')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home())
    check(parser.parse_args().home.resolve())
