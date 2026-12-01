"""Pinned desktop dictation, no capture at installation, and private user settings."""
import hashlib
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from setup import Installer, ROOT, select_components, select_sync_components
import voice_runtime as voice


class VoiceTests(unittest.TestCase):
    def test_optional_desktop_component_and_repeat_sync(self):
        self.assertNotIn('voice', select_components('all'))
        self.assertIn('voice', select_components('all,voice'))
        self.assertIn('voice', select_sync_components('all', ['voice']))

    def test_platforms_and_explicit_unsupported_architecture(self):
        for system, machine, expected in [('Darwin', 'arm64', 'macos-arm64'),
                                          ('Darwin', 'x86_64', 'macos-x64'),
                                          ('Linux', 'aarch64', 'linux-arm64'),
                                          ('Linux', 'x86_64', 'linux-x64'),
                                          ('Windows', 'AMD64', 'windows-x64')]:
            with patch.object(voice.platform, 'system', return_value=system), \
                 patch.object(voice.platform, 'machine', return_value=machine):
                self.assertEqual(voice.platform_key(system == 'Windows'), expected)
        with patch.object(voice.platform, 'machine', return_value='mips'):
            with self.assertRaises(ValueError):
                voice.platform_key(False)

    def test_settings_seed_preserves_personal_preferences(self):
        with tempfile.TemporaryDirectory() as tmp:
            i = Installer(Path(tmp), json.loads((ROOT / 'manifest.json').read_text()))
            self.assertEqual(voice.data_directory(i, 'linux-x64'), i.home / '.local/share/com.pais.handy')
            folder = i.home / 'private settings'
            voice.seed_settings(i, folder)
            path = folder / 'settings_store.json'
            values = json.loads(path.read_text())['settings']
            self.assertFalse(values['auto_submit'])
            self.assertFalse(values['always_on_microphone'])
            self.assertFalse(values['post_process_enabled'])
            self.assertEqual(values['selected_model'], i.manifest['voice']['model']['id'])
            self.assertEqual(values['spoken_languages'], ['hi', 'en'])
            self.assertFalse(values['translate_to_english'])
            path.write_text('{"personal":true}')
            voice.seed_settings(i, folder)
            self.assertEqual(path.read_text(), '{"personal":true}')

    def test_checksum_failure_leaves_destination_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'asset'
            with patch.object(voice, 'download', side_effect=lambda url, dest: dest.write_bytes(b'wrong')):
                with self.assertRaises(ValueError):
                    voice.fetch_checked('https://example.invalid/asset', path, '0' * 64)
            self.assertFalse(path.exists())

    def test_tar_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / 'asset.tar.gz'
            with tarfile.open(archive, 'w:gz') as bundle:
                member = tarfile.TarInfo('../escape'); member.size = 1
                bundle.addfile(member, io.BytesIO(b'x'))
            with self.assertRaises(ValueError):
                voice.extract_mac(archive, Path(tmp) / 'payload')
            self.assertFalse((Path(tmp) / 'escape').exists())

    def test_linux_fresh_repeat_and_modified_binary_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = json.loads((ROOT / 'manifest.json').read_text())
            spec = data['voice']
            spec['platforms']['linux-x64']['sha256'] = hashlib.sha256(b'app').hexdigest()
            spec['model']['sha256'] = hashlib.sha256(b'model').hexdigest()
            i = Installer(Path(tmp) / 'home with spaces', data)
            def fetch(url, dest):
                dest.write_bytes(b'model' if 'huggingface.co' in url else b'app')
            with patch.object(voice, 'platform_key', return_value='linux-x64'), \
                 patch.object(voice, 'download', side_effect=fetch) as download, \
                 patch.object(voice.shutil, 'disk_usage', return_value=SimpleNamespace(free=20 * 1024 ** 3)), \
                 patch.object(voice, 'run', side_effect=AssertionError('Must not launch or record')):
                voice.install(i)
                voice.install(i)
                voice.verify(i)
                self.assertEqual(download.call_count, 2)
                launcher = (i.bin / ('ai-dictate.cmd' if i.windows else 'ai-dictate')).read_text()
                self.assertIn('--appimage-extract-and-run', launcher)
                self.assertIn('XDG_DATA_HOME=', launcher)
                self.assertNotIn('--toggle', launcher)
                Path(i.state['voice']['binary']).write_bytes(b'personal edit')
                with self.assertRaises(ValueError):
                    voice.install(i)

    def test_linux_actual_home_respects_custom_data_location(self):
        with tempfile.TemporaryDirectory() as tmp:
            i = Installer(Path(tmp), {})
            custom = i.home / 'custom data'
            with patch.object(voice.Path, 'home', return_value=i.home), \
                 patch.dict(voice.os.environ, {'XDG_DATA_HOME': str(custom)}):
                self.assertEqual(voice.data_directory(i, 'linux-x64'), custom / 'com.pais.handy')

    def test_redirected_data_outside_home_is_rejected_without_writes(self):
        for key in ('linux-x64', 'windows-x64'):
            with self.subTest(platform=key), tempfile.TemporaryDirectory() as tmp:
                i = Installer(Path(tmp) / 'home', {})
                external = Path(tmp).resolve() / 'external data'
                i.env['APPDATA'] = str(external)
                with patch.object(voice.Path, 'home', return_value=i.home), \
                     patch.dict(voice.os.environ, {'XDG_DATA_HOME': str(external)}):
                    folder = voice.data_directory(i, key)
                    self.assertEqual(folder, external / 'com.pais.handy')
                    with self.assertRaisesRegex(ValueError, 'Destination escapes selected home'):
                        voice.seed_settings(i, folder)
                self.assertFalse(external.exists())

    @unittest.skipIf(os.name == 'nt', 'POSIX bootstrap; native Windows uses install.ps1')
    def test_linux_bootstrap_installs_voice_prerequisites_for_selected_sync(self):
        # Run the real shell entrypoint and canonical component planner. Only OS
        # package commands and the final installer Python are replaced with stubs.
        for action, selection, completed, expected in (
                ('install', 'voice', [], True),
                ('sync', 'all', ['voice'], True),
                ('sync', 'all', [], False),
                ('sync', 'custom', ['voice'], False),
                ('install', 'all', ['voice'], False)):
            with self.subTest(action=action, selection=selection, completed=completed), \
                 tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                home = root / 'home with spaces'
                state = home / '.local/state/ai-setup/state.json'
                state.parent.mkdir(parents=True)
                state.write_text(json.dumps({'completed': completed}))
                commands = root / 'commands'; commands.mkdir()
                log = root / 'packages.log'
                stubs = {
                    'uname': 'echo Linux',
                    'apt-get': 'printf "%s\\n" "$*" >> ' + shlex.quote(str(log)),
                    'apt-cache': 'exit 0',
                    'sudo': 'exec "$@"',
                    'python3': 'exec ' + shlex.quote(sys.executable) + ' "$@"',
                }
                for name, body in stubs.items():
                    path = commands / name
                    path.write_text('#!/bin/sh\n' + body + '\n')
                    path.chmod(0o755)
                python = home / '.local/share/ai-setup/venv/bin/python'
                python.parent.mkdir(parents=True)
                python.write_text('#!/bin/sh\nexit 0\n')
                python.chmod(0o755)
                env = dict(os.environ, PATH=str(commands) + os.pathsep + os.environ['PATH'])
                result = subprocess.run([shutil.which('bash'), str(ROOT / 'install.sh'), action,
                                         '--home', str(home), '--only', selection],
                                        env=env, text=True, capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual('libgtk-layer-shell0' in log.read_text(), expected)

    def test_windows_extracts_without_installing_or_starting_gui(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            def msiexec(args, **kwargs):
                self.assertEqual(args[:4], ['msiexec.exe', '/a', str(root / 'asset.msi'), '/qn'])
                target = root / 'payload'; target.mkdir()
                (target / 'Handy.exe').write_bytes(b'fixture')
            with patch.object(voice, 'run', side_effect=msiexec):
                binary = voice.unpack(root / 'asset.msi', root / 'payload', 'windows-x64', '0.10.2')
                self.assertEqual(binary.name, 'Handy.exe')
