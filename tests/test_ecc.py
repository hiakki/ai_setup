"""Boundaries of selected ECC workflows; no network or real personal scans."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from setup import Installer, ROOT, select_components, select_sync_components, fingerprint
from ecc_runtime import REFERENCES, SKILLS, install_guidance
from quality_runtime import write_launcher


class ECCTests(unittest.TestCase):
    def test_default_and_existing_machine_sync_include_ecc(self):
        self.assertIn('ecc', select_components('all'))
        self.assertIn('ecc', select_sync_components('all', ['custom', 'strix']))
        self.assertNotIn('ecc', select_components('custom'))

    def test_wrapper_rejects_active_flags_and_missing_targets(self):
        for args in (['--fix'], ['--deep'], ['--opus'], ['--sandbox'], ['--watch'],
                     ['--supply-chain-online'], ['--pa', '.'], [], ['--path', '/not-a-real-target']):
            result = subprocess.run([sys.executable, ROOT / 'ecc_audit.py', *args], capture_output=True)
            self.assertEqual(result.returncode, 2, (args, result.stderr))
            self.assertFalse(result.stdout)

    def test_wrapper_runs_only_static_scan_and_preserves_report_and_target(self):
        with tempfile.TemporaryDirectory(prefix='ecc home ') as tmp:
            root = Path(tmp)
            shutil.copy2(ROOT / 'ecc_audit.py', root / 'audit.py')
            fake = root / 'provider.py'
            fake.write_text('import json,sys,pathlib\n'
                'assert sys.argv[1:3] == ["scan", "--path"]\n'
                'assert sys.argv[4:6] == ["--format", "json"]\n'
                'assert sys.argv[6] == "--output" and len(sys.argv) == 8\n'
                'pathlib.Path(sys.argv[7]).write_text(json.dumps({"findings": [{"severity":"critical"}], "summary":{}, "large":"x"*100000}))\n'
                'print("Provider report written")\n'
                'sys.exit(2)\n', encoding='utf-8')
            (root / 'runtime.json').write_text(json.dumps({'node': sys.executable, 'entry': str(fake)}))
            target = root / 'target with spaces'; target.mkdir()
            settings = target / 'settings.json'; settings.write_text('{"keep":true}')
            report = root / 'private-report.json'
            cmd = [sys.executable, root / 'audit.py', '--path', target, '--format', 'json', '--output', report]
            result = subprocess.run(cmd, capture_output=True)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertFalse(result.stdout)
            self.assertEqual(json.loads(report.read_text())['findings'][0]['severity'], 'critical')
            self.assertEqual(len(json.loads(report.read_text())['large']), 100000)
            if os.name != 'nt':
                self.assertEqual(report.stat().st_mode & 0o777, 0o600)
            original = report.read_bytes()
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
            self.assertEqual(report.read_bytes(), original)
            self.assertEqual(settings.read_text(), '{"keep":true}')

    def test_guidance_rerun_provider_preservation_and_edit_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            i = Installer(root / 'home', json.loads((ROOT / 'manifest.json').read_text()))
            source = root / 'provider'; source.mkdir()
            (source / 'LICENSE').write_text('Fixture license')
            for relative in REFERENCES.values():
                path = source / relative; path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('Original upstream reference: ' + relative)
            rules = i.home / '.codex/AGENTS.md'; rules.parent.mkdir(parents=True)
            rules.write_text('Keep personal instructions.\n')
            i.install_skill(ROOT, {'name': 'development-quality', 'path': 'custom/skills/development-quality'})
            install_guidance(i, source, Path('/node'), Path('/entry.js'))
            first = rules.read_bytes()
            install_guidance(i, source, Path('/node'), Path('/entry.js'))
            self.assertEqual(rules.read_bytes(), first)
            for name in SKILLS:
                self.assertEqual((i.home / '.claude/skills' / name).resolve(),
                                 (i.home / '.agents/skills' / name).resolve())
            (i.home / '.aw').mkdir()
            install_guidance(i, source, Path('/node'), Path('/entry.js'))
            for name in SKILLS:
                discovery = i.home / '.claude/skills' / name
                self.assertFalse(discovery.is_symlink())
                i.owned(discovery)
                self.assertEqual(fingerprint(discovery), fingerprint(i.home / '.agents/skills' / name))
            for name, relative in REFERENCES.items():
                self.assertEqual((i.home / '.local/share/ai-setup/ecc/references' / name).read_bytes(),
                                 (source / relative).read_bytes())
            self.assertIn('Keep personal instructions.', rules.read_text())
            self.assertFalse((i.home / '.agents/skills/openrig-team').exists())
            routing = i.home / '.agents/skills/development-quality/SKILL.md'
            self.assertIn('ai-config-audit', routing.read_text())
            local = i.home / '.local/share/ai-setup/ecc/references/skill-create.md'
            local.write_text('Personal correction')
            with self.assertRaisesRegex(ValueError, 'Preserving'):
                install_guidance(i, source, Path('/node'), Path('/entry.js'))
            self.assertEqual(local.read_text(), 'Personal correction')

    def test_invalid_or_missing_provider_reports_fail_without_persisting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copy2(ROOT / 'ecc_audit.py', root / 'audit.py')
            provider = root / 'provider.py'
            (root / 'runtime.json').write_text(json.dumps({'node': sys.executable, 'entry': str(provider)}))
            for content in ('[]', 'null', '"text"', '{invalid', '{}', None):
                with self.subTest(content=content):
                    program = 'import pathlib,sys\n'
                    if content is not None:
                        program += 'pathlib.Path(sys.argv[-1]).write_text(' + repr(content) + ')\n'
                    provider.write_text(program)
                    result = subprocess.run([sys.executable, root / 'audit.py', '--path', root,
                        '--format', 'json', '--output', root / 'report.json'], capture_output=True)
                    self.assertEqual(result.returncode, 1)
                    self.assertFalse(result.stdout)
                    self.assertFalse((root / 'report.json').exists())
                    self.assertNotIn(b'Traceback', result.stderr)
            provider.unlink()
            result = subprocess.run([sys.executable, root / 'audit.py', '--path', root,
                '--format', 'json', '--output', root / 'report.json'], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((root / 'report.json').exists())

    def test_windows_launcher_uses_native_python_and_quoted_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            i = Installer(Path(tmp), {}); i.windows = True
            write_launcher(i, 'ai-config-audit', ['C:/User home/python.exe', 'C:/User home/audit.py'])
            text = (i.bin / 'ai-config-audit.cmd').read_text()
            self.assertIn('"C:/User home/python.exe"', text)
            self.assertIn('DisableDelayedExpansion', text)
            self.assertIn('exit /b %errorlevel%', text)
            self.assertNotIn('wsl', text.lower())


if __name__ == '__main__':
    unittest.main()
