"""Offline safety and distribution contracts for the optional browser."""
import copy
import hashlib
import io
import json
from pathlib import Path
import shutil
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from setup import Installer, ROOT, select_components, select_sync_components
import obscura_runtime as runtime


class ObscuraTests(unittest.TestCase):
    def test_optional_component_survives_full_sync(self):
        self.assertNotIn('obscura', select_components('all'))
        self.assertIn('obscura', select_components('all,obscura'))
        self.assertIn('obscura', select_sync_components('all', ['obscura']))

    def test_platform_selection(self):
        for system, machine, expected in [('Darwin', 'arm64', 'aarch64-macos'),
                ('Darwin', 'x86_64', 'x86_64-macos'), ('Linux', 'aarch64', 'aarch64-linux'),
                ('Linux', 'x86_64', 'x86_64-linux'), ('Windows', 'AMD64', 'x86_64-windows')]:
            with self.subTest(system=system, machine=machine):
                with patch('obscura_runtime.platform.system', return_value=system), \
                     patch('obscura_runtime.platform.machine', return_value=machine), \
                     patch('obscura_runtime.platform.libc_ver', return_value=('glibc', '2.35')):
                    self.assertEqual(runtime.platform_key(system == 'Windows'), expected)
        with patch('obscura_runtime.platform.machine', return_value='ARM64'):
            with self.assertRaisesRegex(ValueError, 'Windows x64'):
                runtime.platform_key(True)
        with patch('obscura_runtime.platform.system', return_value='Linux'), \
             patch('obscura_runtime.platform.machine', return_value='x86_64'), \
             patch('obscura_runtime.platform.libc_ver', return_value=('glibc', '2.31')):
            with self.assertRaisesRegex(ValueError, 'glibc 2.35'):
                runtime.platform_key(False)

    def archive(self, root, windows=False, extra=None):
        archive = root / ('provider.zip' if windows else 'provider.tar.gz')
        names = {'obscura.exe': b'exe', 'obscura-worker.exe': b'worker', 'vcruntime140.dll': b'dll'} if windows else {
            'obscura': b'#!/bin/sh\necho obscura 0.2.7\n', 'obscura-worker': b'worker'}
        names.update(extra or {})
        if windows:
            with zipfile.ZipFile(archive, 'w') as bundle:
                for name, data in names.items():
                    bundle.writestr('release/' + name, data)
        else:
            with tarfile.open(archive, 'w:gz') as bundle:
                for name, data in names.items():
                    entry = tarfile.TarInfo('release/' + name)
                    entry.size = len(data)
                    bundle.addfile(entry, io.BytesIO(data))
        return archive

    def test_archive_keeps_worker_and_windows_dlls(self):
        for windows in (False, True):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                runtime.extract_archive(self.archive(root, windows), root / 'out', windows)
                self.assertTrue((root / 'out' / ('obscura-worker.exe' if windows else 'obscura-worker')).is_file())
                if windows:
                    self.assertEqual((root / 'out/vcruntime140.dll').read_bytes(), b'dll')

    def test_archive_rejects_escape_duplicate_and_symlink(self):
        for windows in (False, True):
            for name in ('../../escape', '../obscura', 'nested/obscura.exe' if windows else 'nested/obscura'):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    with self.assertRaises(ValueError):
                        runtime.extract_archive(self.archive(root, windows, {name: b'bad'}), root / 'out', windows)
                    self.assertFalse((root / 'escape').exists())
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); archive = root / 'links.tar.gz'
            with tarfile.open(archive, 'w:gz') as bundle:
                member = tarfile.TarInfo('obscura'); member.type = tarfile.SYMTYPE
                member.linkname = '/bin/sh'; bundle.addfile(member)
            with self.assertRaises(ValueError):
                runtime.extract_archive(archive, root / 'out', False)

    def test_install_idempotence_checksum_and_local_change_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); archive = self.archive(root)
            manifest = json.loads((ROOT / 'manifest.json').read_text())
            manifest['obscura']['sha256']['aarch64-macos'] = hashlib.sha256(archive.read_bytes()).hexdigest()
            i = Installer(root / 'home with spaces', manifest)
            i.windows = False  # This fixture models the tar/POSIX branch on every CI host.
            rules = i.home / '.codex/AGENTS.md'
            rules.parent.mkdir(parents=True)
            rules.write_text('Personal rule.\n\n' + runtime.AW_BOUNDARY + '\nAW-generated rules.\n')
            provider = root / 'source'; skill = provider / 'skills/obscura'; skill.mkdir(parents=True)
            (skill / 'SKILL.md').write_text('---\nname: obscura\ndescription: Fixture\n---\nUse the browser.')
            (provider / 'LICENSE').write_text('Apache fixture')
            with patch.object(i, 'fetch', return_value=provider), \
                 patch.object(runtime, 'platform_key', return_value='aarch64-macos'), \
                 patch.object(runtime, 'capture', return_value='obscura 0.2.7'), \
                 patch.object(runtime, 'download', side_effect=lambda url, dest: shutil.copyfile(archive, dest)) as download:
                runtime.install(i)
                runtime.install(i)
                self.assertEqual(download.call_count, 1)
                runtime.verify(i)
                self.assertTrue((i.home / '.agents/skills/obscura/SKILL.md').is_file())
                self.assertFalse((i.home / '.claude/skills/obscura').is_symlink())
                text = rules.read_text()
                self.assertLess(text.index('ai-setup:obscura:start'), text.index(runtime.AW_BOUNDARY))
                self.assertIn('Personal rule.', text)
                self.assertIn('AW-generated rules.', text)
                self.assertTrue((i.bin / 'obscura').is_file())
                self.assertFalse((i.home / '.codex/config.toml').exists())
                original_digest = manifest['obscura']['sha256']['aarch64-macos']
                manifest['obscura']['sha256']['aarch64-macos'] = '0' * 64
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    runtime.install(i)
                self.assertEqual(download.call_count, 1)
                manifest['obscura']['sha256']['aarch64-macos'] = original_digest
                binary = Path(i.state['obscura']['binary'])
                binary.write_text('personal modification')
                with self.assertRaisesRegex(ValueError, 'Preserving'):
                    runtime.install(i)
                self.assertEqual(binary.read_text(), 'personal modification')
            other = Installer(root / 'other', copy.deepcopy(manifest))
            other.windows = False
            other.manifest['obscura']['sha256']['aarch64-macos'] = '0' * 64
            with patch.object(runtime, 'platform_key', return_value='aarch64-macos'), \
                 patch.object(runtime, 'download', side_effect=lambda url, dest: shutil.copyfile(archive, dest)):
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    runtime.install(other)
                self.assertFalse((other.bin / 'obscura').exists())


if __name__ == '__main__':
    unittest.main()
