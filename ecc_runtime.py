"""Selected ECC references and static AgentShield; no plugin, hooks or observer."""
import json
from pathlib import Path
import shutil
import sys
import tempfile

from setup import ROOT, capture, fingerprint
from contextmode_runtime import runtime_paths
from quality_runtime import npm_package, target, write_launcher

SKILLS = ('ai-config-audit', 'learning-from-git', 'iterative-context-retrieval')
REFERENCES = {
    'security-scan.md': 'skills/security-scan/SKILL.md',
    'skill-create.md': 'commands/skill-create.md',
    'iterative-retrieval.md': 'skills/iterative-retrieval/SKILL.md',
}


def install_guidance(i, source, node, entry):
    root = i.home / '.local/share/ai-setup/ecc'
    with tempfile.TemporaryDirectory(prefix='ecc-guidance-') as tmp:
        stage = Path(tmp) / 'ecc'
        refs = stage / 'references'
        refs.mkdir(parents=True)
        for name, relative in REFERENCES.items():
            shutil.copy2(source / relative, refs / name)
        shutil.copy2(source / 'LICENSE', refs / 'LICENSE')
        shutil.copy2(ROOT / 'docs/ECC.md', stage / 'README.md')
        shutil.copy2(ROOT / 'ecc_audit.py', stage / 'ai_config_audit.py')
        (stage / 'runtime.json').write_text(json.dumps({
            'node': str(node), 'entry': str(entry),
            'agentshield': i.manifest['ecc']['agentshield'],
            'source': i.spec('ecc-workflows'),
        }, indent=2) + '\n', encoding='utf-8')
        i.copy_tree(stage, root)
    for name in SKILLS:
        i.install_skill(ROOT, {'name': name, 'path': 'custom/skills/' + name})
    # Refresh existing routing without adding OpenRig or quality dependencies to
    # a machine that only requested this small component.
    for name in ('development-quality', 'openrig-team'):
        if (i.home / '.agents/skills' / name).exists():
            i.install_skill(ROOT, {'name': name, 'path': 'custom/skills/' + name})
    for path in (i.home / '.codex/AGENTS.md', i.home / '.claude/CLAUDE.md'):
        i.merge_text(path, (ROOT / 'config/ECC.md').read_text(encoding='utf-8'), 'ecc')
    return root


def install(i):
    system, arch = target(i)
    node, npm = runtime_paths(i)
    if i.windows:
        from windows_runtime import ensure_node
        ensure_node(i, i.manifest['node'])
    else:
        from runtime import ensure_node
        ensure_node(i, i.manifest['node'], {'Darwin': 'darwin', 'Linux': 'linux'}[system], arch)
    source = i.fetch(i.spec('ecc-workflows'))
    _, package = npm_package(i, 'ecc-agentshield', i.manifest['ecc']['agentshield'], node, npm)
    entry = package / 'dist/index.js'
    expected = i.manifest['ecc']['agentshield']['version']
    if capture([node, entry, '--version'], env=i.env, timeout=30) != expected:
        raise ValueError('AgentShield executable version mismatch')
    root = install_guidance(i, source, node, entry)
    write_launcher(i, 'ai-config-audit', [sys.executable, root / 'ai_config_audit.py'])
    i.state['ecc'] = {'manifest': i.manifest['ecc'], 'source': i.spec('ecc-workflows'),
                      'hooks': False, 'observer': False, 'static_only': True}
    i.save()
    verify(i)


def verify(i):
    state = i.state.get('ecc', {})
    if state.get('manifest') != i.manifest['ecc'] or state.get('source') != i.spec('ecc-workflows'):
        raise ValueError('ECC selection missing or outdated; run sync --only ecc')
    root = i.home / '.local/share/ai-setup/ecc'
    i.owned(root)
    launcher = i.bin / ('ai-config-audit.cmd' if i.windows else 'ai-config-audit')
    i.owned(launcher)
    if not launcher.is_file() or not root.is_dir():
        raise ValueError('ECC command or references missing')
    version = capture([sys.executable, root / 'ai_config_audit.py', '--version'], env=i.env, timeout=30)
    if version != i.manifest['ecc']['agentshield']['version']:
        raise ValueError('AgentShield adapter version mismatch')
    package = i.home / '.local/share/ai-setup' / ('ecc-agentshield-' + version)
    i.owned(package)
    if not package.is_dir():
        raise ValueError('Managed AgentShield package missing')
    for name in SKILLS:
        canonical = i.home / '.agents/skills' / name
        discovery = i.home / '.claude/skills' / name
        i.owned(canonical)
        i.owned(discovery)
        if (not (canonical / 'SKILL.md').is_file() or not (discovery / 'SKILL.md').is_file() or
                fingerprint(discovery.resolve()) != fingerprint(canonical.resolve())):
            raise ValueError('Missing shared ECC skill: ' + name)
