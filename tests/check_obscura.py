"""Native Obscura CLI, worker and stdio MCP proof against a private local fixture."""
import argparse
import contextlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from setup import Installer, ROOT, command_args
from smoke import RPC
from obscura_runtime import verify


class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b'''<!doctype html><title>Obscura fixture</title>
        <h1>Extraction fixture</h1><p id="result">Before JavaScript</p>
        <a href="/reference">Source reference</a>
        <script>document.querySelector('#result').textContent='Verified JavaScript';</script>'''
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        return  # The deterministic fixture has no application request logs.


def check(i):
    verify(i)
    launcher = i.bin / ('obscura.cmd' if i.windows else 'obscura')
    env = dict(i.env)
    env.pop('OBSCURA_ALLOW_PRIVATE_NETWORK', None)
    def invoke(args, success=True):
        result = subprocess.run(command_args([launcher, *args], env=env), env=env,
                                capture_output=True, text=True, encoding='utf-8', timeout=45)
        if success:
            assert result.returncode == 0, result.stderr
        else:
            assert result.returncode != 0, 'Expected private-network rejection'
        return result

    assert invoke(['--version']).stdout.strip() == 'obscura ' + i.manifest['obscura']['version']
    server = ThreadingHTTPServer(('127.0.0.1', 0), FixtureHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = 'http://127.0.0.1:' + str(server.server_port)
    try:
        blocked = invoke(['fetch', base, '--dump', 'text', '--timeout', '5'], success=False)
        assert 'private' in blocked.stderr.lower(), blocked.stderr
        page = invoke(['--allow-private-network', 'fetch', base, '--dump', 'markdown',
                       '--wait', '0', '--timeout', '10']).stdout
        assert 'Verified JavaScript' in page and 'Source reference' in page, page
        batch = invoke(['--allow-private-network', 'scrape', base + '/one', base + '/two',
                        '--eval', 'document.title', '--format', 'json', '--concurrency', '2',
                        '--timeout', '10']).stdout
        result = json.loads(batch)
        rows = result['results']
        assert result['total_urls'] == 2 and len(rows) == 2, result
        assert all(row.get('eval') == 'Obscura fixture' and not row.get('error') for row in rows), rows
        with tempfile.TemporaryDirectory(prefix='obscura-mcp-') as tmp:
            with contextlib.closing(RPC([launcher, '--allow-private-network', 'mcp'],
                                       env=env, cwd=Path(tmp))) as rpc:
                names = {tool['name'] for tool in rpc.call('tools/list', {})['tools']}
                assert {'browser_navigate', 'browser_markdown', 'browser_evaluate'} <= names, names
                rpc.call('tools/call', {'name': 'browser_navigate', 'arguments': {'url': base}})
                markdown = rpc.call('tools/call', {'name': 'browser_markdown', 'arguments': {}})
                assert 'Verified JavaScript' in json.dumps(markdown), markdown
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
    return {'status': 'passed', 'platform': sys.platform,
            'version': i.manifest['obscura']['version'],
            'checks': ['native launcher', 'private networks blocked by default',
                       'JavaScript-to-Markdown extraction', 'parallel batch worker',
                       'stdio MCP initialize/discovery/navigation/extraction', 'global provider skill'],
            'not_tested': ['Chromium parity', 'comparative speed/memory', 'media/editor support']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home())
    args = parser.parse_args()
    i = Installer(args.home, json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8')))
    report = i.state_dir / 'obscura-report.json'
    report.parent.mkdir(parents=True, exist_ok=True)
    try:
        result = check(i)
    except Exception as exc:
        report.write_text(json.dumps({'status': 'failed', 'platform': sys.platform,
                                      'error': str(exc)}, indent=2) + '\n', encoding='utf-8')
        raise
    report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
