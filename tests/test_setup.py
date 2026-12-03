import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class InstallerTests(unittest.TestCase):
    def setUp(self):
        work = REPO / '.work'
        work.mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=work)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.home = self.root / 'home with spaces'
        self.source = self.root / 'provider'
        skill = self.source / 'skills/example'
        skill.mkdir(parents=True)
        (skill / 'SKILL.md').write_text('---\nname: example\ndescription: Example skill\n---\nRead references/details.md and ../../shared.md\n')
        (self.source / 'shared.md').write_text('Provider-level reference\n')
        (skill / 'references').mkdir()
        (skill / 'references/details.md').write_text('Supporting asset\n')
        (skill / 'scripts').mkdir()
        (skill / 'scripts/helper.py').write_text('def answer():\n    return 42\n')
        agent = self.source / 'agents'
        agent.mkdir()
        (agent / 'reviewer.md').write_text('---\nname: Test Reviewer\ndescription: Reviews code\n---\nCheck real behavior.\n')
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                 'commit', '--no-verify', '-qm', 'Fixture')
        self.revision = self.git('rev-parse', 'HEAD').strip()
        self.manifest = self.root / 'manifest.json'
        self.data = {'schema': 1, 'sources': [{'id': 'example', 'url': str(self.source),
                     'revision': self.revision, 'skills': [{'path': 'skills/example', 'name': 'example',
                     'extra_files': {'shared.md': 'references/shared.md'},
                     'link_rewrites': {'../../shared.md': 'references/shared.md'}}],
                     'agents': ['agents/reviewer.md']}], 'npm': {}}
        self.manifest.write_text(json.dumps(self.data))

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.source), *args], text=True)

    def run_setup(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(REPO / 'setup.py'), *args,
                                 '--home', str(self.home), '--manifest', str(self.manifest)],
                                text=True, capture_output=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_plan_does_not_create_home_or_fetch(self):
        self.run_setup('plan')
        self.assertFalse(self.home.exists())

    def test_merge_text_inserts_before_aw_boundary_and_survives_regeneration(self):
        from setup import Installer
        i = Installer(self.home, self.data)
        path = self.home / '.codex/AGENTS.md'
        path.parent.mkdir(parents=True)
        boundary = '<!-- aw-managed: content below is regenerated -->'
        prefix = '# Personal instructions\n\n'
        suffix = boundary + '\nOld generated rules\n'
        path.write_text(prefix + suffix)
        i.merge_text(path, 'Shared instructions', 'fixture')
        first = path.read_text()
        self.assertTrue(first.startswith(prefix))
        self.assertTrue(first.endswith(suffix))
        self.assertLess(first.index('<!-- ai-setup:fixture:start -->'), first.index(boundary))
        i.merge_text(path, 'Shared instructions', 'fixture')
        self.assertEqual(path.read_text(), first)
        # AW replaces only its generated suffix, keeping the custom prefix.
        path.write_text(first[:first.index(boundary)] + boundary + '\nNew generated rules\n')
        self.assertIn('Shared instructions', path.read_text())
        regenerated = path.read_text()
        i.merge_text(path, 'Shared instructions', 'fixture')
        self.assertEqual(path.read_text(), regenerated)

    def test_merge_text_relocates_existing_aw_suffix_block_and_preserves_other_text(self):
        from setup import Installer
        for replacement in ('Original instructions', 'Updated instructions'):
            with self.subTest(replacement=replacement):
                i = Installer(self.home, self.data)
                path = self.home / '.claude/CLAUDE.md'
                path.parent.mkdir(parents=True, exist_ok=True)
                boundary = '<!-- aw-managed: generated section -->'
                start, end = '<!-- ai-setup:fixture:start -->', '<!-- ai-setup:fixture:end -->'
                original_block = start + '\nOriginal instructions\n' + end
                old = '# Personal\n\n' + boundary + '\nGenerated before\n\n' + original_block + '\n\nGenerated after\n'
                path.write_text(old)
                key = '.claude/CLAUDE.md:fixture'
                i.state.setdefault('blocks', {})[key] = original_block
                i.save()
                i.merge_text(path, replacement, 'fixture')
                first = path.read_text()
                new_block = start + '\n' + replacement + '\n' + end
                self.assertLess(first.index(start), first.index(boundary))
                self.assertEqual(first.replace(new_block + '\n\n', '', 1), old.replace(original_block, '', 1))
                self.assertEqual(i.state['blocks'][key], new_block)
                i.merge_text(path, replacement, 'fixture')
                self.assertEqual(path.read_text(), first)

    def test_merge_text_refuses_edited_block_below_aw_boundary(self):
        from setup import Installer
        i = Installer(self.home, self.data)
        path = self.home / '.codex/AGENTS.md'
        path.parent.mkdir(parents=True)
        i.merge_text(path, 'Managed instructions', 'fixture')
        edited = '<!-- aw-managed: generated section -->\n' + path.read_text().replace('Managed instructions', 'Personal edit')
        path.write_text(edited)
        with self.assertRaisesRegex(ValueError, 'Preserving changed managed block'):
            i.merge_text(path, 'Updated instructions', 'fixture')
        self.assertEqual(path.read_text(), edited)

    def test_backups_preserve_same_named_targets_with_fixed_clock(self):
        from unittest.mock import patch
        from setup import Installer
        i = Installer(self.home, self.data)
        targets = [self.home / client / 'skills/example' for client in ('.agents', '.claude')]
        with patch('setup.time.time_ns', return_value=1):
            for target in targets:
                i.copy_tree(self.source / 'skills/example', target)
                i.copy_tree(self.source / 'skills/example', target)
                i.copy_tree(self.source / 'skills/example', target)
        backups = list((i.state_dir / 'backups').glob('*/.*/skills/example/SKILL.md'))
        self.assertEqual(len(backups), 4)
        self.assertTrue(all(p.read_bytes() == (self.source / 'skills/example/SKILL.md').read_bytes() for p in backups))

    def test_aw_discovery_materializes_and_updates_owned_skills(self):
        from setup import Installer, is_link
        i = Installer(self.home, self.data)
        (self.home / '.aw').mkdir(parents=True)
        source = self.home / '.agents/skills/example'
        target = self.home / '.claude/skills/example'
        i.copy_tree(self.source / 'skills/example', source)
        i.link(target, source)
        self.assertFalse(is_link(target))
        self.assertEqual((target / 'SKILL.md').read_bytes(), (source / 'SKILL.md').read_bytes())
        (source / 'SKILL.md').write_text('Updated upstream guidance\n')
        i.remember(source)
        i.link(target, source)
        self.assertEqual((target / 'SKILL.md').read_text(), 'Updated upstream guidance\n')
        (target / 'SKILL.md').write_text('Personal edit\n')
        with self.assertRaisesRegex(ValueError, 'Preserving unmanaged'):
            i.link(target, source)

    def test_aw_materialization_failure_restores_existing_managed_link(self):
        from unittest.mock import patch
        from setup import Installer, fingerprint, is_link
        i = Installer(self.home, self.data)
        source = self.home / '.agents/skills/example'
        target = self.home / '.claude/skills/example'
        i.copy_tree(self.source / 'skills/example', source)
        i.link(target, source)
        original = fingerprint(target)
        before = i.state_file.read_bytes()
        (self.home / '.aw').mkdir()

        def interrupted_copy(source, target, **kwargs):
            target = Path(target)
            target.mkdir()
            (target / 'partial').write_text('Incomplete copy\n')
            raise OSError('fixture copy interrupted')

        with patch('setup.shutil.copytree', side_effect=interrupted_copy):
            with self.assertRaisesRegex(OSError, 'fixture copy interrupted'):
                i.link(target, source)
        self.assertTrue(is_link(target))
        self.assertEqual(fingerprint(target), original)
        self.assertEqual((target / 'SKILL.md').read_bytes(), (source / 'SKILL.md').read_bytes())
        self.assertEqual(i.state_file.read_bytes(), before)
        with patch.object(i, 'copy_tree', side_effect=ValueError('fixture source validation')):
            with self.assertRaisesRegex(ValueError, 'fixture source validation'):
                i.link(target, source)
        self.assertEqual(fingerprint(target), original)
        i.link(target, source)
        self.assertFalse(is_link(target))
        self.assertEqual((target / 'SKILL.md').read_bytes(), (source / 'SKILL.md').read_bytes())

    def test_link_replaces_owned_directory_with_backup_and_repeats(self):
        from setup import Installer, is_link
        i = Installer(self.home, self.data)
        source = self.home / '.agents/skills/example'
        target = self.home / '.claude/skills/example'
        i.copy_tree(self.source / 'skills/example', source)
        i.copy_tree(source, target)
        original = (target / 'SKILL.md').read_bytes()
        i.link(target, source)
        self.assertTrue(is_link(target))
        self.assertEqual(target.resolve(), source.resolve())
        backups = list((i.state_dir / 'backups').glob('*/.claude/skills/example/SKILL.md'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)
        i.link(target, source)
        self.assertEqual(len(list((i.state_dir / 'backups').glob('*/.claude/skills/example/SKILL.md'))), 1)

    def test_link_preserves_edited_owned_directory(self):
        from setup import Installer, is_link
        i = Installer(self.home, self.data)
        source = self.home / '.agents/skills/example'
        target = self.home / '.claude/skills/example'
        i.copy_tree(self.source / 'skills/example', source)
        i.copy_tree(source, target)
        (target / 'SKILL.md').write_text('Personal changes\n')
        with self.assertRaisesRegex(ValueError, 'Preserving unmanaged or locally edited path'):
            i.link(target, source)
        self.assertFalse(is_link(target))
        self.assertEqual((target / 'SKILL.md').read_text(), 'Personal changes\n')

    def test_link_failure_restores_owned_directory(self):
        from unittest.mock import patch
        from setup import Installer, is_link
        i = Installer(self.home, self.data)
        i.windows = False  # Inject failure before any platform-specific link creation.
        source = self.home / '.agents/skills/example'
        target = self.home / '.claude/skills/example'
        i.copy_tree(self.source / 'skills/example', source)
        i.copy_tree(source, target)
        original = (target / 'SKILL.md').read_bytes()
        with patch.object(Path, 'symlink_to', side_effect=OSError('Link unavailable')):
            with self.assertRaisesRegex(OSError, 'Link unavailable'):
                i.link(target, source)
        self.assertFalse(is_link(target))
        self.assertEqual((target / 'SKILL.md').read_bytes(), original)
        i.owned(target)

    def test_learning_guidance_and_custom_skill_transition_repeats(self):
        from unittest.mock import patch
        from setup import Installer, is_link
        import learning_runtime
        fixture = self.root / 'learning source'
        for name in learning_runtime.SKILLS:
            skill = fixture / 'custom/skills' / name
            skill.mkdir(parents=True)
            (skill / 'SKILL.md').write_text(f'---\nname: {name}\ndescription: Fixture\n---\nGuidance\n')
        for source in learning_runtime.GUIDANCE.values():
            path = fixture / source
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('Fixture instructions\n')
        i = Installer(self.home, self.data)
        target = self.home / '.claude/skills/cross-model-quality'
        with patch.object(learning_runtime, 'ROOT', fixture):
            for _ in range(2):
                learning_runtime.install_guidance(i)
                self.assertFalse(is_link(target))
                i.install_skill(fixture / 'custom/skills',
                                {'name': 'cross-model-quality', 'path': 'cross-model-quality'})
                self.assertTrue(is_link(target))
                self.assertEqual((target / 'SKILL.md').read_bytes(),
                                 (fixture / 'custom/skills/cross-model-quality/SKILL.md').read_bytes())

    def test_custom_delivery_routing_preserves_rules_and_detects_edits(self):
        import shutil
        from unittest.mock import patch
        from setup import Installer
        fixture = self.root / 'central checkout'
        skills = ('coordinated-delivery', 'evidence-led-debugging', 'build-usable-apps',
                  'development-quality', 'reliable-web-app-operations')
        for skill in skills:
            shutil.copytree(REPO / 'custom/skills' / skill,
                            fixture / 'custom/skills' / skill)
        (fixture / 'config').mkdir()
        shutil.copy2(REPO / 'config/COORDINATED_DELIVERY.md', fixture / 'config/COORDINATED_DELIVERY.md')
        configs = [self.home / '.codex/AGENTS.md', self.home / '.claude/CLAUDE.md']
        for config in configs:
            config.parent.mkdir(parents=True)
            config.write_text('Keep my team rules.\n')
        i = Installer(self.home, {'sources': []})
        with patch('setup.ROOT', fixture):
            i.custom()
            before = [p.read_bytes() for p in configs]
            for p in configs:
                self.assertIn('Keep my team rules.', p.read_text())
                self.assertEqual(p.read_text().count('<!-- ai-setup:delivery:start -->'), 1)
            self.assertTrue((self.home / '.agents/skills/coordinated-delivery/references/handoffs.md').is_file())
            # Newly referenced workflows and evals must reach both clients intact.
            for skill in skills:
                source = fixture / 'custom/skills' / skill
                for artifact in source.rglob('*'):
                    if artifact.is_file():
                        for client in ('.agents', '.claude'):
                            installed = self.home / client / 'skills' / skill / artifact.relative_to(source)
                            self.assertEqual(installed.read_bytes(), artifact.read_bytes())
            i.custom()
            self.assertEqual([p.read_bytes() for p in configs], before)
            # A legitimate central update replaces only its managed block.
            guidance = fixture / 'config/COORDINATED_DELIVERY.md'
            guidance.write_text(guidance.read_text() + '\nUpdated central guidance.\n')
            i.custom()
            self.assertIn('Updated central guidance.', configs[0].read_text())
            edited = configs[0].read_text().replace('Updated central guidance.', 'Personal override.')
            configs[0].write_text(edited)
            with self.assertRaisesRegex(ValueError, 'Preserving changed managed block'):
                i.custom()
            self.assertEqual(configs[0].read_text(), edited)

    def test_supporting_directory_is_installed_and_repeats(self):
        from setup import Installer
        runtime = self.source / 'runtime'
        runtime.mkdir()
        (runtime / 'render.mjs').write_text('export const ready = true;\n')
        i = Installer(self.home, self.data)
        entry = dict(self.data['sources'][0]['skills'][0], extra_files={'runtime': 'runtime'})
        for _ in range(2):
            i.install_skill(self.source, entry)
            self.assertEqual((self.home / '.agents/skills/example/runtime/render.mjs').read_bytes(),
                             (runtime / 'render.mjs').read_bytes())
        installed = self.home / '.agents/skills/example/runtime/render.mjs'
        installed.write_text('personal change')
        with self.assertRaises(Exception):
            i.install_skill(self.source, entry)
        self.assertEqual(installed.read_text(), 'personal change')

    @unittest.skipIf(os.name == 'nt', 'Creating symlinks requires Windows privileges')
    def test_supporting_directory_rejects_escape(self):
        from setup import Installer
        runtime = self.source / 'runtime'
        runtime.mkdir()
        outside = self.root / 'private.txt'
        outside.write_text('private')
        (runtime / 'escape').symlink_to(outside)
        i = Installer(self.home, self.data)
        entry = dict(self.data['sources'][0]['skills'][0], extra_files={'runtime': 'runtime'})
        with self.assertRaisesRegex(ValueError, 'escape'):
            i.install_skill(self.source, entry)
        self.assertFalse((self.home / '.agents/skills/example').exists())

    @unittest.skipIf(os.name == 'nt', 'Creating symlinks requires Windows privileges')
    def test_supporting_directory_rejects_nested_link_escape(self):
        from setup import Installer
        runtime = self.source / 'runtime'
        runtime.mkdir()
        sibling = self.source / 'sibling'
        sibling.mkdir()
        outside = self.root / 'private.txt'
        outside.write_text('private')
        (sibling / 'nested').symlink_to(outside)
        (runtime / 'internal-link').symlink_to(sibling, target_is_directory=True)
        i = Installer(self.home, self.data)
        entry = dict(self.data['sources'][0]['skills'][0], extra_files={'runtime': 'runtime'})
        with self.assertRaisesRegex(ValueError, 'escape'):
            i.install_skill(self.source, entry)
        self.assertFalse((self.home / '.agents/skills/example').exists())

    def test_existing_sparse_provider_expands_at_same_revision(self):
        from setup import Installer
        i = Installer(self.home, self.data)
        spec = dict(self.data['sources'][0], sparse=['skills/example'])
        source = i.fetch(spec)
        self.assertFalse((source / 'agents/reviewer.md').exists())
        spec['sparse'].append('agents')
        self.assertEqual(i.fetch(spec), source)
        self.assertTrue((source / 'agents/reviewer.md').is_file())
        self.assertTrue((source / 'skills/example/SKILL.md').is_file())

    def test_antislop_global_routing_preserves_personal_rules_and_repeats(self):
        self.data['sources'][0]['id'] = 'anti-slop'
        self.manifest.write_text(json.dumps(self.data))
        config = self.home / '.codex/AGENTS.md'
        config.parent.mkdir(parents=True)
        config.write_text('Keep my personal instruction.\n')
        self.run_setup('install', '--only', 'skills')
        first = config.read_text()
        self.assertIn('ai-setup:antislop:start', first)
        self.assertIn('Keep my personal instruction.', first)
        self.assertIn('antislop-copywriting', first)
        self.assertIn('ai-setup:antislop:start', (self.home / '.claude/CLAUDE.md').read_text())
        self.run_setup('install', '--only', 'skills')
        self.assertEqual(config.read_text(), first)
        config.write_text(first.replace('Anti Slop quality checks', 'My edited quality checks'))
        self.run_setup('install', '--only', 'skills', ok=False)
        self.assertIn('My edited quality checks', config.read_text())

    def test_real_install_assets_roles_rules_and_idempotence(self):
        self.home.mkdir()
        config = self.home / '.codex/AGENTS.md'
        config.parent.mkdir()
        config.write_text('Existing personal rule.\n')
        self.run_setup('install', '--only', 'skills,agents,rules')
        skill = self.home / '.agents/skills/example'
        self.assertEqual((skill / 'references/details.md').read_text(), 'Supporting asset\n')
        self.assertEqual((skill / 'references/shared.md').read_text(), 'Provider-level reference\n')
        self.assertIn('references/shared.md', (skill / 'SKILL.md').read_text())
        self.assertEqual((self.home / '.claude/skills/example').resolve(), skill.resolve())
        self.assertTrue((self.home / '.codex/agents/test-reviewer.toml').is_file())
        self.assertIn('Existing personal rule.', config.read_text())
        before = config.read_bytes()
        self.run_setup('install', '--only', 'skills,agents,rules')
        self.assertEqual(config.read_bytes(), before)
        env = dict(__import__('os').environ, HOME=str(self.home), XDG_CONFIG_HOME=str(self.home / '.config'))
        ignored = subprocess.run(['git', '-C', str(self.source), 'check-ignore', '--no-index', '.agents/project-context.md'],
                                 env=env, text=True, capture_output=True)
        self.assertEqual(ignored.returncode, 0, ignored.stderr)
        self.run_setup('verify')

    def test_modified_global_rules_are_preserved(self):
        self.run_setup('install', '--only', 'rules')
        path = self.home / '.codex/AGENTS.md'
        content = path.read_text().replace('ai-setup:rules:start -->', 'ai-setup:rules:start -->\nMy change')
        path.write_text(content)
        self.run_setup('install', '--only', 'rules', ok=False)
        self.assertEqual(path.read_text(), content)

    def test_shared_design_guidance_reaches_both_clients_and_survives_update(self):
        for relative in ('.codex/AGENTS.md', '.claude/CLAUDE.md'):
            path = self.home / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('Keep my personal instruction.\n')
        self.run_setup('install', '--only', 'custom,rules')
        reference = 'references/shared-design-ownership.md'
        source = REPO / 'custom/skills/build-usable-apps'
        installed = self.home / '.agents/skills/build-usable-apps'
        self.assertEqual((installed / reference).read_text(), (source / reference).read_text())
        self.assertIn(reference, (installed / 'SKILL.md').read_text())
        self.assertEqual((self.home / '.claude/skills/build-usable-apps' / reference).read_text(),
                         (source / reference).read_text())
        # The task/handoff acceptance instructions must travel with the skill,
        # not exist only in the source checkout or one agent client.
        acceptance_files = ('SKILL.md', 'references/acceptance.md')
        for relative in acceptance_files:
            for client in (installed, self.home / '.claude/skills/build-usable-apps'):
                self.assertEqual((client / relative).read_bytes(),
                                 (source / relative).read_bytes())
        rules = (REPO / 'config/GLOBAL_RULES.md').read_text().replace(
            '{{REFERENCE}}', str(self.home / '.local/share/ai-setup/reference'))
        before = {}
        for relative in ('.codex/AGENTS.md', '.claude/CLAUDE.md'):
            body = (self.home / relative).read_text()
            self.assertIn(rules.rstrip(), body)
            self.assertIn('Keep my personal instruction.', body)
            before[relative] = body
        self.run_setup('update', '--only', 'custom,rules')
        for relative, body in before.items():
            self.assertEqual((self.home / relative).read_text(), body)
        self.assertEqual((installed / reference).read_text(), (source / reference).read_text())
        for relative in acceptance_files:
            self.assertEqual((installed / relative).read_bytes(),
                             (source / relative).read_bytes())
        # Personal changes must block replacement, never be silently discarded.
        edited = (installed / reference).read_text() + '\nPersonal design exception.\n'
        (installed / reference).write_text(edited)
        self.run_setup('update', '--only', 'custom,rules', ok=False)
        self.assertEqual((installed / reference).read_text(), edited)

    @unittest.skipUnless(os.name == 'nt', 'Windows refuses replacing read-only files')
    def test_agent_rerun_preserves_unchanged_read_only_file(self):
        self.run_setup('install', '--only', 'agents')
        path = self.home / '.claude/agents/test-reviewer.md'
        before = path.read_bytes()
        modified = path.stat().st_mtime_ns
        path.chmod(0o444)
        try:
            self.run_setup('install', '--only', 'agents')
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(path.stat().st_mtime_ns, modified)
            self.assertFalse(path.with_name(path.name + '.ai-setup-tmp').exists())
            self.run_setup('verify')
        finally:
            path.chmod(0o666)

    def test_agent_rerun_still_preserves_local_edits(self):
        self.run_setup('install', '--only', 'agents')
        path = self.home / '.claude/agents/test-reviewer.md'
        path.write_text('My edited role\n')
        result = self.run_setup('install', '--only', 'agents', ok=False)
        self.assertIn('locally edited path', result.stderr)
        self.assertEqual(path.read_text(), 'My edited role\n')

    def test_python_helper_execution_does_not_look_like_a_user_edit(self):
        self.run_setup('install', '--only', 'skills')
        scripts = self.home / '.agents/skills/example/scripts'
        subprocess.run([sys.executable, '-c',
                        'import sys; sys.path.insert(0, sys.argv[1]); import helper; assert helper.answer() == 42',
                        str(scripts)], check=True)
        self.assertTrue((scripts / '__pycache__').is_dir())
        self.run_setup('verify')
        self.run_setup('install', '--only', 'skills')

    def test_unmanaged_skill_collision_is_preserved(self):
        target = self.home / '.agents/skills/example'
        target.mkdir(parents=True)
        (target / 'SKILL.md').write_text('My skill')
        self.run_setup('install', '--only', 'skills', ok=False)
        self.assertEqual((target / 'SKILL.md').read_text(), 'My skill')

    def test_local_asset_edit_blocks_rerun_and_verify(self):
        self.run_setup('install', '--only', 'skills')
        target = self.home / '.agents/skills/example/references/details.md'
        target.write_text('My edit')
        self.run_setup('install', '--only', 'skills', ok=False)
        self.run_setup('verify', ok=False)
        self.assertEqual(target.read_text(), 'My edit')

    def test_wrong_revision_fails_without_installed_skill(self):
        self.data['sources'][0]['revision'] = '0' * 40
        self.manifest.write_text(json.dumps(self.data))
        self.run_setup('install', '--only', 'skills', ok=False)
        self.assertFalse((self.home / '.agents/skills/example').exists())

    def test_parent_directory_link_cannot_escape_home(self):
        outside = self.root / 'outside'
        outside.mkdir()
        self.home.mkdir()
        target = self.home / '.agents'
        if os.name == 'nt':
            import _winapi
            _winapi.CreateJunction(str(outside), str(target))
        else:
            target.symlink_to(outside, target_is_directory=True)
        self.run_setup('install', '--only', 'skills', ok=False)
        self.assertEqual(list(outside.iterdir()), [])

    def test_unknown_component_fails_before_writing(self):
        self.run_setup('install', '--only', 'skils', ok=False)
        self.assertFalse(self.home.exists())


if __name__ == '__main__':
    unittest.main()
