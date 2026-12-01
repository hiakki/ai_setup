"""Real static scanner checks on synthetic configurations, never personal data."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from setup import Installer, ROOT, command_args, fingerprint
from ecc_runtime import SKILLS, REFERENCES, verify


def snapshot(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file()}


def check(i):
    verify(i)
    launcher = i.bin / ('ai-config-audit.cmd' if i.windows else 'ai-config-audit')
    def invoke(args):
        return subprocess.run(command_args([launcher, *args], env=i.env), env=i.env,
                              capture_output=True, text=True, encoding='utf-8', timeout=150)
    assert invoke(['--help']).returncode == 0
    assert invoke(['--version']).stdout.strip() == i.manifest['ecc']['agentshield']['version']
    with tempfile.TemporaryDirectory(prefix='ecc scan ') as tmp:
        root = Path(tmp)
        target = root / '.claude'; target.mkdir()
        settings = target / 'settings.json'
        settings.write_text(json.dumps({'permissions': {'allow': ['Read', 'Bash(*)']}}))
        before = snapshot(target)
        unsafe = invoke(['--path', target, '--format', 'json'])
        assert unsafe.returncode == 2, unsafe.stderr
        bad = json.loads(unsafe.stdout)
        assert bad['summary']['critical'] > 0, bad['summary']
        assert any(f['category'] == 'permissions' and f['severity'] == 'critical'
                   for f in bad['findings']), 'Broad shell permission was not detected'
        assert snapshot(target) == before, 'Static scan modified its target'
        # Exercise the real provider's early critical-exit behavior above 64 KiB.
        # Each server has a deliberately unrestricted shell command, no execution.
        mcp = target / 'mcp.json'
        mcp.write_text(json.dumps({'mcpServers': {
            f'fixture-{n}': {'command': 'bash', 'args': ['-c', 'echo fixture']}
            for n in range(150)}}))
        large = invoke(['--path', target, '--format', 'json'])
        assert large.returncode == 2, large.stderr
        assert len(large.stdout.encode('utf-8')) > 65536, 'Fixture did not exercise large output'
        assert json.loads(large.stdout)['summary']['critical'] > 0
        mcp.unlink()
        settings.write_text(json.dumps({'permissions': {'allow': ['Read'], 'deny': ['Bash(*)']}}))
        safe = invoke(['--path', target, '--format', 'json'])
        assert safe.returncode == 0, safe.stderr
        good = json.loads(safe.stdout)
        assert good['summary']['critical'] == 0, good['summary']
        assert not any(f['category'] == 'permissions' and f['severity'] == 'critical'
                       for f in good['findings']), 'Deny rule incorrectly treated as unrestricted allow'
        for flag in ('--fix', '--opus', '--sandbox', '--deep', '--supply-chain-online'):
            result = invoke(['--path', target, flag])
            assert result.returncode == 2 and not result.stdout, flag
        output = root / 'private.json'
        saved = invoke(['--path', target, '--format', 'json', '--output', output])
        assert saved.returncode == 0 and not saved.stdout
        assert json.loads(output.read_text())['summary']['critical'] == 0
        original = output.read_bytes()
        assert invoke(['--path', target, '--output', output]).returncode == 2
        assert output.read_bytes() == original
        missing = invoke(['--path', root / 'missing'])
        assert missing.returncode == 2 and not missing.stdout
    references = i.home / '.local/share/ai-setup/ecc/references'
    for name in (*REFERENCES, 'LICENSE'):
        assert (references / name).stat().st_size > 0
    for name in SKILLS:
        assert (i.home / '.agents/skills' / name / 'SKILL.md').is_file()
        assert fingerprint((i.home / '.claude/skills' / name).resolve()) == fingerprint((i.home / '.agents/skills' / name).resolve())
    return {'status': 'passed', 'platform': sys.platform,
            'checks': ['native launcher', 'real permission positive/negative controls',
                       'read-only target', 'active options rejected', 'private report handling',
                       'missing target rejected', 'large critical report is valid JSON',
                       'shared skills and pinned references'],
            'limits': ['synthetic scanner fixtures only', 'no measured model-quality improvement',
                       'no proof of comprehensive skill-injection or Codex coverage']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home())
    args = parser.parse_args()
    i = Installer(args.home, json.loads((ROOT / 'manifest.json').read_text(encoding='utf-8')))
    report = i.state_dir / 'ecc-report.json'
    report.unlink(missing_ok=True)
    try:
        result = check(i)
    except Exception as exc:
        report.write_text(json.dumps({'status': 'failed', 'error': str(exc)}), encoding='utf-8')
        raise
    report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
