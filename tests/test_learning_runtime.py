"""Distribution and coexistence contracts for the learning component."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from setup import Installer, ROOT, select_components, select_sync_components
import learning_runtime as runtime


class LearningRuntimeTests(unittest.TestCase):
    def test_default_install_and_existing_machine_sync_include_learning(self):
        self.assertIn('learning', select_components('all'))
        self.assertIn('learning', select_sync_components('all', ['custom']))
        self.assertEqual(select_components('learning'), ['learning'])

    def fixture(self, directory):
        source = directory / 'source'
        for name in ('learning_loop.py', 'learning_agents.py', 'collaboration_loop.py',
                     'collaboration_store.py', 'collaboration_agents.py', 'evaluations/quality/agent_provider.py',
                     'docs/VERIFIED_LEARNING.md', 'evaluations/learning/local.example.json',
                     'docs/CROSS_MODEL_QUALITY.md', 'custom/skills/verified-agent-learning/SKILL.md',
                     'custom/skills/cross-model-quality/SKILL.md',
                     'custom/skills/cross-model-quality/references/claude-led-design.md', 'config/LEARNING.md',
                     'config/COLLABORATION.md'):
            target = source / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text('fixture ' + name, encoding='utf-8')
        return source

    @staticmethod
    def version(argv, **_kwargs):
        return 'ai-collaborate 1.0.0' if Path(argv[1]).name == 'collaboration_loop.py' else 'ai-learn 1.0.0'

    def test_install_reinstall_preserve_rules_and_detect_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = self.fixture(directory)
            i = Installer(directory / 'home with spaces', json.loads((ROOT / 'manifest.json').read_text()))
            rules = i.home / '.codex/AGENTS.md'
            rules.parent.mkdir(parents=True)
            rules.write_text('Personal instructions\n\n' + runtime.AW_BOUNDARY + '\nGenerated instructions\n')
            with patch.object(runtime, 'ROOT', source), patch.object(runtime, 'capture', side_effect=self.version):
                runtime.install(i)
                runtime.install(i)
                runtime.verify(i)
                self.assertTrue((i.home / '.local/share/ai-setup/learning/agent_provider.py').is_file())
                self.assertTrue((i.home / '.local/share/ai-setup/learning/collaboration_loop.py').is_file())
                self.assertTrue((i.home / '.local/share/ai-setup/learning/CROSS_MODEL_QUALITY.md').is_file())
                self.assertFalse((i.home / '.claude/skills/verified-agent-learning').is_symlink())
                self.assertTrue((i.home / '.claude/skills/cross-model-quality/SKILL.md').is_file())
                for client in ('.agents', '.claude'):
                    installed = i.home / client / 'skills/cross-model-quality/references/claude-led-design.md'
                    self.assertEqual(installed.read_text(),
                                     (source / 'custom/skills/cross-model-quality/references/claude-led-design.md').read_text())
                self.assertFalse((i.home / '.claude/skills/cross-model-quality').is_symlink())
                self.assertLess(rules.read_text().index('ai-setup:learning:start'), rules.read_text().index(runtime.AW_BOUNDARY))
                self.assertLess(rules.read_text().index('ai-setup:collaboration:start'), rules.read_text().index(runtime.AW_BOUNDARY))
                self.assertIn('Personal instructions', rules.read_text())
                self.assertIn('Generated instructions', rules.read_text())
                self.assertFalse((i.home / '.codex/config.toml').exists())
                managed = i.home / '.local/share/ai-setup/learning/learning_loop.py'
                managed.write_text('personal edit')
                with self.assertRaisesRegex(ValueError, 'Preserving'):
                    runtime.install(i)
                self.assertEqual(managed.read_text(), 'personal edit')

    def test_windows_launcher_is_native_and_quotes_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = self.fixture(directory)
            i = Installer(directory / 'home with spaces', json.loads((ROOT / 'manifest.json').read_text()))
            i.windows = True
            with patch.object(runtime, 'ROOT', source), patch.object(runtime, 'capture', side_effect=self.version):
                runtime.install(i)
                launcher = (i.bin / 'ai-learn.cmd').read_text()
                self.assertIn('learning_loop.py"', launcher)
                self.assertIn('%*', launcher)
                self.assertNotIn('wsl', launcher.lower())
                collaboration = (i.bin / 'ai-collaborate.cmd').read_text()
                self.assertIn('collaboration_loop.py"', collaboration)
                self.assertIn('%*', collaboration)
                self.assertNotIn('wsl', collaboration.lower())

    def test_changed_repository_requires_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = self.fixture(directory)
            i = Installer(directory / 'home', json.loads((ROOT / 'manifest.json').read_text()))
            with patch.object(runtime, 'ROOT', source), patch.object(runtime, 'capture', side_effect=self.version):
                runtime.install(i)
                (source / 'learning_agents.py').write_text('new provider behavior')
                with self.assertRaisesRegex(ValueError, 'sync --only learning'):
                    runtime.verify(i)
                runtime.install(i)
                runtime.verify(i)


if __name__ == '__main__':
    unittest.main()
