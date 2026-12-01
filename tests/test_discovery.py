"""Recover discovery after a different installer removes another owner's links."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest

from hub import Hub, fingerprint
from setup import Installer


class DiscoveryRepairTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve()
        self.installer = Installer(self.home, {'sources': []})
        self.source = self.home / '.agents/skills/example'
        self.source.mkdir(parents=True)
        (self.source / 'SKILL.md').write_text('Example skill\n')
        self.installer.remember(self.source)
        self.target = self.home / '.claude/skills/example'
        self.installer.link(self.target, self.source)
        if os.name == 'nt':
            self.target.rmdir()
        else:
            self.target.unlink()
        self.instructions = self.home / '.codex/AGENTS.md'
        self.installer.merge_text(self.instructions, 'Shared guidance', 'test')
        self.instructions.write_text('Other provider rules\n')
        self.hub = Hub(self.home)

    def repair(self, apply=False):
        with contextlib.redirect_stdout(io.StringIO()):
            return self.hub.repair_discovery(apply)

    def test_preview_apply_and_repeat_preserve_other_provider(self):
        before = self.installer.state_file.read_bytes()
        preview = self.repair()
        self.assertEqual((preview['links'], preview['blocks']), (1, 1))
        self.assertFalse(self.target.exists())
        self.assertEqual(self.instructions.read_text(), 'Other provider rules\n')
        self.repair(True)
        self.assertEqual(self.target.resolve(), self.source)
        self.assertIn('Other provider rules', self.instructions.read_text())
        self.assertIn('Shared guidance', self.instructions.read_text())
        self.assertEqual(self.installer.state_file.read_bytes(), before)
        repeated = self.repair(True)
        self.assertEqual((repeated['links'], repeated['blocks']), (0, 0))
        backups = list((self.installer.state_dir / 'backups').glob('discovery-*/AGENTS.md'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), 'Other provider rules\n')

    def test_preserves_changed_source_and_instruction_block(self):
        (self.source / 'SKILL.md').write_text('User changes\n')
        self.instructions.write_text('<!-- ai-setup:test:start -->\nEdited\n<!-- ai-setup:test:end -->\n')
        original = self.instructions.read_bytes()
        result = self.repair(True)
        self.assertEqual(result['skipped'], 2)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.instructions.read_bytes(), original)

    def test_aw_cleanup_cannot_remove_repaired_discovery(self):
        self.instructions.write_text('Personal rules\n<!-- aw-managed: generated below -->\nOld AW rules\n')
        self.repair(True)
        self.assertFalse(self.target.is_symlink())
        self.assertFalse(getattr(self.target, 'is_junction', lambda: False)())
        content = self.instructions.read_text()
        self.assertLess(content.index('Shared guidance'), content.index('<!-- aw-managed:'))
        # Model the inspected AW behavior: remove discovery links, regenerate suffix.
        for entry in self.target.parent.iterdir():
            if entry.is_symlink():
                entry.unlink()
        self.instructions.write_text(content.split('<!-- aw-managed:', 1)[0] + '<!-- aw-managed: refreshed -->\nNew AW rules\n')
        self.assertTrue((self.target / 'SKILL.md').is_file())
        repeated = self.repair(True)
        self.assertEqual((repeated['links'], repeated['blocks']), (0, 0))
        import shutil
        shutil.rmtree(self.target)
        self.assertEqual(self.repair(True)['links'], 1)
        self.assertTrue((self.target / 'SKILL.md').is_file())

    def test_preserves_existing_destination(self):
        self.target.mkdir()
        (self.target / 'SKILL.md').write_text('Another owner\n')
        self.repair(True)
        self.assertEqual((self.target / 'SKILL.md').read_text(), 'Another owner\n')

    def test_failed_materialization_leaves_missing_target_and_can_retry(self):
        from unittest.mock import patch
        (self.home / '.aw').mkdir()
        before = self.installer.state_file.read_bytes()

        def interrupted_copy(source, target):
            target = Path(target)
            target.mkdir()
            (target / 'partial').write_text('Incomplete copy\n')
            raise OSError('fixture copy interrupted')

        with patch('hub.shutil.copytree', side_effect=interrupted_copy):
            with self.assertRaisesRegex(OSError, 'fixture copy interrupted'):
                self.repair(True)
        self.assertFalse(self.target.exists())
        self.assertEqual(self.installer.state_file.read_bytes(), before)
        self.assertEqual(self.instructions.read_text(), 'Other provider rules\n')
        self.assertEqual(self.repair(True)['links'], 1)
        self.assertEqual((self.target / 'SKILL.md').read_bytes(), (self.source / 'SKILL.md').read_bytes())
        self.assertEqual(self.repair(True)['links'], 0)

    def test_refuses_unowned_source_and_external_source(self):
        state = json.loads(self.installer.state_file.read_text())
        del state['files']['.agents/skills/example']
        self.installer.state_file.write_text(json.dumps(state))
        self.assertEqual(self.repair(True)['skipped'], 1)
        self.assertFalse(self.target.exists())
        state['files']['.claude/skills/example'] = 'link:' + str(self.home.parent / 'other-user')
        self.installer.state_file.write_text(json.dumps(state))
        self.assertEqual(self.repair(True)['skipped'], 1)
        self.assertFalse(self.target.exists())

    def test_status_reports_missing_links_and_blocks(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.hub.status()
        self.assertIn('MISSING: .claude/skills/example', output.getvalue())
        self.assertIn('MISSING/MODIFIED BLOCK: .codex/AGENTS.md:test', output.getvalue())


if __name__ == '__main__':
    unittest.main()
