#!/usr/bin/env python3
"""Distribute approved ai_setup revisions without repeating machine bootstrap."""
import argparse
import contextlib
import functools
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import shlex
import subprocess
import sys
import tempfile
import time
import uuid

DEFAULT_SOURCE = 'https://github.com/hiakki/ai_setup.git'
SHARED = ('skills', 'agents', 'custom', 'rules', 'docs', 'hub', 'hindsight')
HELD_LOCKS = {}


def run(args, **kwargs):
    return subprocess.run(list(map(str, args)), check=True, **kwargs)


def capture(args):
    return subprocess.check_output(list(map(str, args)), text=True, encoding='utf-8').strip()


def linked(path):
    return path.is_symlink() or getattr(path, 'is_junction', lambda: False)()


def fingerprint(path):
    if getattr(path, 'is_junction', lambda: False)():
        return 'junction:' + str(path.resolve())
    if path.is_symlink():
        return 'link:' + os.readlink(path)
    if path.is_file():
        return hashlib.sha256(path.read_bytes()).hexdigest()
    if path.is_dir():
        entries = [(str(p.relative_to(path)), fingerprint(p)) for p in sorted(path.rglob('*'))
                   if (p.is_file() or p.is_symlink()) and '__pycache__' not in p.parts
                   and p.suffix != '.pyc' and p.name != '.DS_Store']
        return hashlib.sha256(json.dumps(entries).encode()).hexdigest()
    return None


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')
    temp.chmod(0o600)
    temp.replace(path)


def has_aw_discovery(home):
    """Detect the other installer's discovery ownership without invoking it."""
    if (home / '.aw').is_dir() or (home / '.aw_registry').is_dir():
        return True
    for relative in ('.codex/AGENTS.md', '.claude/CLAUDE.md'):
        path = home / relative
        if path.is_file() and '<!-- aw-managed:' in path.read_text(encoding='utf-8'):
            return True
    return False


def state_paths(state):
    return set(state.get('files', {})) | set(state.get('configuration', {})) | {
        key.rsplit(':', 1)[0] for key in state.get('blocks', {})}


def safe(home, relative):
    path = home / relative
    if not path.is_relative_to(home) or not path.parent.resolve().is_relative_to(home):
        raise ValueError('Path escapes the selected home: ' + relative)
    return path


@contextlib.contextmanager
def operation_lock(home, allow_inherited=False):
    home = Path(home).resolve()
    if home in HELD_LOCKS:
        yield
        return
    path = safe(home, '.local/state/ai-setup/hub.lock')
    if linked(path):
        raise ValueError('Refusing linked hub lock')
    inherited = os.environ.get('AI_SETUP_HUB_LOCK_TOKEN') if allow_inherited else None
    if inherited and path.exists():
        try:
            # Windows byte-range locks deny reads too. The ownership record
            # starts after the reserved lock byte so an authorized child can read it.
            with path.open('rb') as owner_stream:
                if os.name == 'nt':
                    owner_stream.seek(1)
                owner = json.loads(owner_stream.read().decode('utf-8'))
        except (ValueError, OSError):
            owner = {}
        if owner.get('token') == inherited and owner.get('home') == str(home):
            HELD_LOCKS[home] = inherited
            try:
                yield
            finally:
                HELD_LOCKS.pop(home, None)
            return
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.open('a+b') as stream:
        if os.name == 'nt':
            import msvcrt
            if stream.seek(0, os.SEEK_END) == 0:
                stream.write(b'0')
                stream.flush()
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            try:
                token = uuid.uuid4().hex
                stream.seek(0)
                stream.truncate()
                stream.write(b'\0' + json.dumps({'home': str(home), 'token': token}).encode())
                stream.flush()
                HELD_LOCKS[home] = token
                yield
            finally:
                HELD_LOCKS.pop(home, None)
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                token = uuid.uuid4().hex
                stream.seek(0)
                stream.truncate()
                stream.write(json.dumps({'home': str(home), 'token': token}).encode())
                stream.flush()
                HELD_LOCKS[home] = token
                yield
            finally:
                HELD_LOCKS.pop(home, None)
                fcntl.flock(stream, fcntl.LOCK_UN)


def serialized(method):
    @functools.wraps(method)
    def call(self, *args, **kwargs):
        with operation_lock(self.home):
            return method(self, *args, **kwargs)
    return call


def backup_entry(path, destination):
    if linked(path):
        return {'kind': 'junction' if getattr(path, 'is_junction', lambda: False)() else 'link',
                'target': str(path.resolve()) if not path.is_symlink() else os.readlink(path)}
    if path.is_dir():
        shutil.copytree(path, destination, symlinks=True)
        return {'kind': 'directory'}
    if path.is_file():
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        return {'kind': 'file'}
    return {'kind': 'absent'}


class Hub:
    def __init__(self, home):
        self.home = Path(home).resolve()
        self.state_file = self.home / '.local/state/ai-setup/state.json'
        self.root = self.home / '.local/share/ai-setup'
        self.history = self.home / '.local/state/ai-setup/updates'

    def state(self):
        return json.loads(self.state_file.read_text(encoding='utf-8')) if self.state_file.exists() else {}

    def status(self):
        state = self.state()
        print('Home:', self.home)
        completed = state.get('completed', [])
        print('Installed components:', ', '.join(completed) or 'none')
        print('Shared update components:', ', '.join(c for c in SHARED if c in completed) or 'none')
        print('Library source (not proof of runtime sync):', state.get('hub', {}).get('revision', 'local checkout / not recorded'))
        operation = state.get('last_operation', {})
        if operation:
            print('Last operation:', operation.get('action'), operation.get('status'),
                  operation.get('revision'), '(local changes)' if operation.get('dirty') else '')
        synced = state.get('last_sync')
        print('Last verified machine sync:', json.dumps(synced) if synced else 'not recorded')
        print('Runtime/new component refresh: ai-setup sync; update refreshes shared content only.')
        print('Shared docs:', self.root / 'docs/README.md')
        for relative, expected in state.get('files', {}).items():
            actual = fingerprint(safe(self.home, relative))
            if actual != expected:
                print('MISSING:' if actual is None else 'LOCAL EDIT:', relative)
        for key, block in state.get('blocks', {}).items():
            path = safe(self.home, key.rsplit(':', 1)[0])
            if not path.exists() or block not in path.read_text(encoding='utf-8'):
                print('MISSING/MODIFIED BLOCK:', key)
        print('Discovery recovery: ai-setup repair-discovery (preview), then --apply.')
        for record in sorted(self.history.glob('*/update.json'), reverse=True)[:3]:
            data = json.loads(record.read_text(encoding='utf-8'))
            print('Update:', record.parent.name, data['status'], data['revision'])

    @serialized
    def repair_discovery(self, apply=False):
        """Restore only absent recorded skill links and client instruction blocks."""
        state = self.state()
        links, blocks, skipped = [], {}, []
        materialize = has_aw_discovery(self.home)
        for relative, expected in state.get('files', {}).items():
            parts = Path(relative).parts
            if len(parts) != 3 or parts[0] not in ('.agents', '.claude', '.codex') or parts[1] != 'skills':
                continue
            source_record = state.get('discovery_sources', {}).get(relative)
            if not isinstance(expected, str) or (not expected.startswith(('link:', 'junction:')) and not source_record):
                continue
            target = safe(self.home, relative)
            if fingerprint(target) == expected and target.exists():
                continue
            if target.exists() or linked(target):
                skipped.append(relative + ': existing/changed path; preserved')
                continue
            kind, recorded = ('copy', source_record) if source_record else expected.split(':', 1)
            source = Path(recorded)
            if not source.is_absolute():
                source = target.parent / source
            source = source.resolve()
            if not source.is_relative_to(self.home):
                skipped.append(relative + ': source outside selected home')
                continue
            source_key = source.relative_to(self.home).as_posix()
            if (not source.is_dir() or source_key not in state.get('files', {}) or
                    fingerprint(source) != state['files'][source_key]):
                skipped.append(relative + ': source missing, changed or not owned')
                continue
            links.append((relative, target, source, kind, recorded))
        for key, block in state.get('blocks', {}).items():
            relative, marker = key.rsplit(':', 1)
            if relative not in ('.codex/AGENTS.md', '.claude/CLAUDE.md'):
                continue
            path = safe(self.home, relative)
            if linked(path):
                skipped.append(key + ': linked instruction file; preserved')
                continue
            old = path.read_text(encoding='utf-8') if path.exists() else ''
            start, end = f'<!-- ai-setup:{marker}:start -->', f'<!-- ai-setup:{marker}:end -->'
            if block in old:
                continue
            if start in old or end in old or not block.startswith(start + '\n') or not block.endswith(end):
                skipped.append(key + ': edited/malformed block; preserved')
                continue
            blocks.setdefault(path, []).append((key, block))
        for relative, target, source, kind, recorded in links:
            print('RESTORE LINK:' if apply else 'WOULD RESTORE LINK:', relative)
            if apply:
                target.parent.mkdir(parents=True, exist_ok=True)
                if materialize or kind == 'copy':
                    # Publish only a complete copy. A failed copy must leave the
                    # target absent so the next repair can retry safely.
                    with tempfile.TemporaryDirectory(prefix='.discovery-', dir=target.parent) as temporary:
                        staged = Path(temporary) / 'payload'
                        shutil.copytree(source, staged)
                        staged.rename(target)
                    state['files'][relative] = fingerprint(target)
                    state.setdefault('discovery_sources', {})[relative] = str(source)
                    atomic_json(self.state_file, state)
                elif kind == 'junction':
                    import _winapi
                    _winapi.CreateJunction(str(source), str(target))
                else:
                    target.symlink_to(recorded, target_is_directory=True)
        for path, entries in blocks.items():
            for key, _ in entries:
                print('RESTORE BLOCK:' if apply else 'WOULD RESTORE BLOCK:', key)
            if apply:
                old = path.read_text(encoding='utf-8') if path.exists() else ''
                backup_root = safe(self.home, '.local/state/ai-setup/backups')
                backup_root.mkdir(parents=True, exist_ok=True, mode=0o700)
                backup = Path(tempfile.mkdtemp(prefix='discovery-', dir=backup_root))
                if path.exists():
                    shutil.copy2(path, backup / path.name)
                    (backup / path.name).chmod(0o600)
                path.parent.mkdir(parents=True, exist_ok=True)
                marker = old.find('<!-- aw-managed:')
                before, after = (old[:marker], old[marker:]) if marker >= 0 else (old, '')
                text = before.rstrip() + ('\n\n' if before.strip() else '') + '\n\n'.join(block for _, block in entries) + '\n'
                if after:
                    text += '\n' + after
                path.write_text(text, encoding='utf-8')
        for reason in skipped:
            print('PRESERVED:', reason)
        result = {'links': len(links), 'blocks': sum(map(len, blocks.values())), 'skipped': len(skipped), 'applied': apply}
        print('Discovery repair:', json.dumps(result))
        return result

    def checkout(self, source, ref):
        if not ref or ref.startswith('-') or any(c in ref for c in '\r\n\0'):
            raise ValueError('Invalid Git revision')
        releases = self.root / 'releases'
        safe(self.home, str(releases.relative_to(self.home)))
        releases.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=releases) as temporary:
            clone = Path(temporary) / 'checkout'
            run(['git', 'init', '-q', clone])
            run(['git', '-C', clone, 'config', 'core.longpaths', 'true'])
            run(['git', '-C', clone, 'remote', 'add', 'origin', source])
            env = dict(os.environ, GIT_TERMINAL_PROMPT='0')
            run(['git', '-C', clone, 'fetch', '-q', '--depth=1', 'origin', ref], env=env, timeout=180)
            revision = capture(['git', '-C', clone, 'rev-parse', 'FETCH_HEAD^{commit}'])
            run(['git', '-C', clone, 'checkout', '-q', '--detach', revision])
            for filename in ('hub.py', 'setup.py', 'manifest.json'):
                if not (clone / filename).is_file():
                    raise ValueError('Selected revision has no shared hub support. Publish the updated ai_setup first.')
            # Use a fresh immutable checkout even when a previous cache was edited.
            destination = releases / (revision + '-' + str(time.time_ns()))
            clone.rename(destination)
        return destination, revision

    @serialized
    def sync(self, source, ref, only=None, dry_run=False):
        if not self.state_file.exists():
            raise ValueError('Bootstrap this machine with install.sh or install.ps1 first.')
        state = self.state()
        edited = [name for name, expected in state.get('files', {}).items()
                  if fingerprint(safe(self.home, name)) not in (None, expected)]
        for key, block in state.get('blocks', {}).items():
            path = safe(self.home, key.rsplit(':', 1)[0])
            if path.exists() and block not in path.read_text(encoding='utf-8'):
                edited.append(key)
        if edited and not dry_run:
            raise ValueError('Preserving local edits; reconcile before full sync:\n' + '\n'.join(edited))
        checkout, revision = self.checkout(source, ref)
        selected = only or 'all'
        if dry_run:
            run([sys.executable, checkout / 'setup.py', 'plan', '--sync',
                 '--home', self.home, '--only', selected])
            if edited:
                print('Sync would stop for local edits:\n' + '\n'.join(edited))
            return
        if sys.platform == 'win32':
            command = ['powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                       checkout / 'install.ps1', '-Action', 'sync', '-HomeDirectory', self.home,
                       '-Only', selected, '-RepositoryDirectory', checkout]
        else:
            command = ['bash', checkout / 'install.sh', 'sync', '--home', self.home, '--only', selected]
        print('Syncing machine from', revision, flush=True)
        # OS packages/runtimes cannot use the shared-content rollback mechanism.
        # Component ownership/backups remain authoritative; failed syncs are retried.
        run(command, env=dict(os.environ, AI_SETUP_HUB_LOCK_TOKEN=HELD_LOCKS.get(self.home, '')))

    def snapshot_paths(self, state, checkout, selected):
        paths = set()
        manifest = json.loads((checkout / 'manifest.json').read_text(encoding='utf-8'))
        names = set()
        if 'skills' in selected:
            names.update(entry['name'] for spec in manifest['sources'] for entry in spec.get('skills', []))
        if 'custom' in selected:
            names.update(p.parent.name for p in (checkout / 'custom/skills').glob('*/SKILL.md'))
        for name in names:
            if not re.fullmatch('[a-z0-9][a-z0-9-]*', name):
                raise ValueError('Invalid skill in source manifest: ' + name)
            paths.update(('.agents/skills/' + name, '.claude/skills/' + name))
        for relative in state_paths(state):
            if 'agents' in selected and relative.startswith(('.codex/agents/', '.claude/agents/')):
                paths.add(relative)
            if 'rules' in selected and relative.startswith('.local/share/ai-setup/reference/'):
                paths.add(relative)
        if 'docs' in selected:
            paths.add('.local/share/ai-setup/docs')
        if 'hub' in selected:
            paths.update(('.local/share/ai-setup/hub.py', '.local/share/ai-setup/library.py',
                          '.local/share/ai-setup/agent_wiki_server.py',
                          '.local/share/ai-setup/agent-wiki-server.json',
                          '.local/bin/ai-setup', '.local/bin/ai-setup.cmd',
                          '.local/bin/ai-agent-wiki-server',
                          '.local/bin/ai-agent-wiki-server.cmd'))
            paths.update(('.local/share/ai-setup/git-hooks', '.local/state/ai-setup/library.json', '.gitconfig'))
            for name in ('AI_READY_PROJECTS.md', 'PROJECT_INSTRUCTIONS_TEMPLATE.md', 'CENTRAL_LIBRARY.md', 'ai-local.gitignore', 'WINDOWS.md'):
                paths.add('.local/share/ai-setup/reference/' + name)
        if set(selected) & {'custom', 'rules', 'hub', 'hindsight'}:
            paths.update(('.codex/AGENTS.md', '.claude/CLAUDE.md'))
        if 'hindsight' in selected:
            paths.update(('.codex/config.toml', '.claude.json'))
        if 'rules' in selected:
            paths.update(('.gitconfig', '.config/git/ignore', '.profile', '.bashrc', '.zshrc'))
        return paths

    @serialized
    def update(self, source, ref, only=None):
        if not self.state_file.exists():
            raise ValueError('Bootstrap this machine with install.sh or install.ps1 first.')
        before = self.state()
        selected = [x.strip() for x in only.split(',')] if only else [
            c for c in SHARED if c in before.get('completed', [])]
        if not selected or set(selected) - set(SHARED):
            raise ValueError('Update selects only shared components: ' + ','.join(SHARED))
        if set(selected) - set(before.get('completed', [])):
            raise ValueError('Bootstrap newly selected components before updating them.')
        checkout, revision = self.checkout(source, ref)
        # Validate the downloaded selection before taking a snapshot or mutating installation.
        run([sys.executable, checkout / 'setup.py', 'plan', '--home', self.home, '--only', ','.join(selected)])
        paths = self.snapshot_paths(before, checkout, selected)
        size = 0
        for relative in paths:
            path = safe(self.home, relative)
            if linked(path):
                continue
            size += sum(p.stat().st_size for p in path.rglob('*') if p.is_file() and not linked(p)) if path.is_dir() else path.stat().st_size if path.is_file() else 0
        if shutil.disk_usage(self.home).free < size * 2 + 1024 * 1024:
            raise ValueError('Insufficient free disk space for the shared-content recovery snapshot')
        snapshot = self.history / str(time.time_ns())
        safe(self.home, str(snapshot.relative_to(self.home)))
        snapshot.mkdir(parents=True, mode=0o700)
        entries = {}
        for relative in sorted(paths):
            path = safe(self.home, relative)
            entries[relative] = backup_entry(path, snapshot / 'files' / relative)
            entries[relative]['before'] = fingerprint(path)
        atomic_json(snapshot / 'state.json', before)
        record = {'status': 'running', 'source': source, 'revision': revision,
                  'components': selected, 'entries': entries}
        atomic_json(snapshot / 'update.json', record)
        try:
            environment = dict(os.environ, AI_SETUP_HUB_LOCK_TOKEN=HELD_LOCKS[self.home])
            run([sys.executable, checkout / 'setup.py', 'update', '--home', self.home,
                 '--only', ','.join(selected)], env=environment)
        except (OSError, subprocess.CalledProcessError):
            record['status'] = 'failed'
            raise
        else:
            record['status'] = 'applied'
        finally:
            after = self.state()
            for relative in (state_paths(after) - state_paths(before)) | set(entries):
                entry = entries.setdefault(relative, {'kind': 'absent', 'before': None})
                entry['after'] = fingerprint(safe(self.home, relative))
            record['after_state'] = fingerprint(self.state_file)
            atomic_json(snapshot / 'update.json', record)
            print('Recovery snapshot:', snapshot.name, flush=True)
        after.setdefault('hub', {}).update(source=source, revision=revision, ref=ref)
        atomic_json(self.state_file, after)
        record['after_state'] = fingerprint(self.state_file)
        atomic_json(snapshot / 'update.json', record)
        print('Updated shared content to', revision)

    @serialized
    def rollback(self):
        records = sorted(self.history.glob('*/update.json'), reverse=True)
        if not records:
            raise ValueError('No update snapshot exists')
        record_file = records[0]
        record = json.loads(record_file.read_text(encoding='utf-8'))
        if record['status'] not in ('applied', 'failed'):
            raise ValueError('Latest update is running or already rolled back; inspect its recovery record.')
        changes = {name: entry for name, entry in record['entries'].items()
                   if entry.get('before') != entry.get('after')}
        # Preflight every changed destination before restoring anything.
        if fingerprint(self.state_file) != record.get('after_state'):
            raise ValueError('Installer state changed after this update; reconcile before rollback.')
        for relative, entry in record['entries'].items():
            if fingerprint(safe(self.home, relative)) != entry.get('after'):
                raise ValueError('Preserving edits made after the update: ' + relative)
        prior = json.loads((record_file.parent / 'state.json').read_text(encoding='utf-8'))
        for relative, entry in changes.items():
            path = safe(self.home, relative)
            if path.exists() or linked(path):
                quarantined = record_file.parent / 'replaced' / relative
                quarantined.parent.mkdir(parents=True, exist_ok=True)
                path.rename(quarantined)
            original = record_file.parent / 'files' / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if entry['kind'] == 'directory':
                shutil.copytree(original, path, symlinks=True)
            elif entry['kind'] == 'file':
                shutil.copy2(original, path)
            elif entry['kind'] == 'link':
                path.symlink_to(entry['target'], target_is_directory=True)
            elif entry['kind'] == 'junction':
                import _winapi
                _winapi.CreateJunction(entry['target'], str(path))
        atomic_json(self.state_file, prior)
        record['status'] = 'rolled-back'
        atomic_json(record_file, record)
        print('Restored shared content from update', record_file.parent.name)

    @serialized
    def contribute(self, name, checkout, new_custom=False):
        if not re.fullmatch('[a-z0-9][a-z0-9-]*', name):
            raise ValueError('Invalid skill name')
        state = self.state()
        if name not in state.get('hub', {}).get('custom_skills', []) and not new_custom:
            raise ValueError('Provider skill or unknown provenance. Use --new-custom only for your own new skill.')
        checkout = Path(checkout).resolve()
        if not (checkout / 'manifest.json').is_file() or not (checkout / 'custom/skills').is_dir():
            raise ValueError('Choose an ai_setup source checkout')
        source = self.home / '.agents/skills' / name
        target = checkout / 'custom/skills' / name
        if linked(source) or not (source / 'SKILL.md').is_file() or not source.resolve().is_relative_to(self.home):
            raise ValueError('Installed skill is missing or outside selected home')
        if not target.parent.resolve().is_relative_to(checkout) or linked(target):
            raise ValueError('Contribution destination escapes source checkout')
        baseline = state.get('files', {}).get('.agents/skills/' + name)
        actual = fingerprint(target)
        if actual == fingerprint(source):
            print('Source already matches installed skill:', name)
            return
        if actual is not None and actual != baseline:
            raise ValueError('Source checkout has independent edits; reconcile them before exporting: ' + str(target))
        for p in source.rglob('*'):
            if linked(p) or p.name == '.git' or p.name == '.env' or p.name.startswith('.env.'):
                raise ValueError('Remove private environment files or links before sharing: ' + str(p.relative_to(source)))
        with tempfile.TemporaryDirectory(dir=target.parent) as temporary:
            payload = Path(temporary) / name
            shutil.copytree(source, payload, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.DS_Store'))
            if target.exists():
                backup = self.history / ('contribution-' + str(time.time_ns())) / name
                backup.parent.mkdir(parents=True, mode=0o700)
                shutil.copytree(target, backup)
                shutil.rmtree(target)
            payload.rename(target)
        print('Exported to', target)
        print('Review the diff and provenance, validate, then commit and push. Nothing was published.')


def docs(i):
    """Install a portable read-only reference bundle once per user, not per project."""
    from setup import ROOT
    with tempfile.TemporaryDirectory() as temporary:
        bundle = Path(temporary) / 'docs'
        bundle.mkdir()
        for directory in ('docs', 'custom', 'config'):
            shutil.copytree(ROOT / directory, bundle / directory,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.DS_Store'))
        for filename in ('README.md', 'manifest.json'):
            shutil.copy2(ROOT / filename, bundle / filename)
        i.copy_tree(bundle, i.home / '.local/share/ai-setup/docs')


def install(i):
    from setup import ROOT, venv_python
    destination = i.home / '.local/share/ai-setup/hub.py'
    i.write(destination, (ROOT / 'hub.py').read_text(encoding='utf-8'))
    i.write(i.home / '.local/share/ai-setup/library.py', (ROOT / 'library.py').read_text(encoding='utf-8'))
    wiki_manager = i.home / '.local/share/ai-setup/agent_wiki_server.py'
    i.write(wiki_manager, (ROOT / 'agent_wiki_server.py').read_text(encoding='utf-8'))
    wiki = i.manifest['agent_wiki']
    i.write(i.home / '.local/share/ai-setup/agent-wiki-server.json',
            json.dumps(wiki, indent=2) + '\n', mode=0o600)
    reference = i.home / '.local/share/ai-setup/reference'
    for name in ('AI_READY_PROJECTS.md', 'PROJECT_INSTRUCTIONS_TEMPLATE.md', 'CENTRAL_LIBRARY.md', 'ai-local.gitignore', 'WINDOWS.md'):
        source = ROOT / 'config' / name
        if source.exists():
            i.write(reference / name, source.read_text(encoding='utf-8').replace('{{REFERENCE}}', str(reference)))
    python = venv_python(i.home / '.local/share/ai-setup/venv')
    if not python.exists():
        python = Path(sys.executable)
    if i.windows:
        wrapper = '@echo off\n"' + str(python).replace('%', '%%') + '" "' + str(destination).replace('%', '%%') + '" %*\nexit /b %errorlevel%\n'
        i.write(i.bin / 'ai-setup.cmd', wrapper)
        wiki_wrapper = ('@echo off\n"' + str(python).replace('%', '%%') + '" "' +
                        str(wiki_manager).replace('%', '%%') + '" %*\nexit /b %errorlevel%\n')
        i.write(i.bin / 'ai-agent-wiki-server.cmd', wiki_wrapper)
    else:
        i.write(i.bin / 'ai-setup', '#!/bin/sh\nexec ' + shlex.quote(str(python)) + ' ' +
                shlex.quote(str(destination)) + ' "$@"\n', mode=0o755)
        i.write(i.bin / 'ai-agent-wiki-server', '#!/bin/sh\nexec ' + shlex.quote(str(python)) + ' ' +
                shlex.quote(str(wiki_manager)) + ' "$@"\n', mode=0o755)
    record = i.state.setdefault('hub', {})
    record['custom_skills'] = sorted(p.parent.name for p in (ROOT / 'custom/skills').glob('*/SKILL.md'))
    try:
        revision = capture(['git', '-C', ROOT, 'rev-parse', 'HEAD'])
        dirty = capture(['git', '-C', ROOT, 'status', '--porcelain'])
        record['revision'] = revision + (' (local changes)' if dirty else '')
    except subprocess.CalledProcessError:
        record['revision'] = 'local directory without Git revision'
    record['checkout'] = str(ROOT)
    i.save()
    guidance = (ROOT / 'config/CENTRAL_ROUTING.md').read_text(encoding='utf-8')\
        .replace('{{REFERENCE}}', str(reference))\
        .replace('{{DOCS}}', str(i.home / '.local/share/ai-setup/docs'))
    for path in (i.home / '.codex/AGENTS.md', i.home / '.claude/CLAUDE.md'):
        i.merge_text(path, guidance, 'hub')
    import library
    library_hub = Hub(i.home)
    config = library.settings(library_hub)
    if not config.get('checkout') and (ROOT / '.git').exists() and not ROOT.is_relative_to(library_hub.root / 'releases'):
        library.bind(library_hub, ROOT)
    # An explicit operator disable survives reinstall/update.
    if config.get('guard_enabled', True):
        library.install_guard(library_hub)


def main():
    import library
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home', type=Path, default=Path.home())
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('status')
    repair = commands.add_parser('repair-discovery', help='Preview restoration of absent managed skill links and client instruction blocks')
    repair.add_argument('--apply', action='store_true', help='Restore missing entries; preserve existing edits')
    search = commands.add_parser('search', help='Search central checkouts and installed skills, agents and docs')
    search.add_argument('query')
    search.add_argument('--limit', type=int, default=20)
    search.add_argument('--refresh', action='store_true', help='Apply a central update before searching; fail if refresh fails')
    location = commands.add_parser('library', help='Show or bind central authoring checkouts')
    location.add_argument('--checkout', type=Path)
    location.add_argument('--private', action='store_true', help='Declare the bound repository an authorized private library')
    check = commands.add_parser('check-project', help='Reject project-local library files in the staged diff or a CI commit range')
    check.add_argument('--project', type=Path, default=Path.cwd())
    scope = check.add_mutually_exclusive_group()
    scope.add_argument('--base', help='Compare this approved base commit to HEAD for CI')
    scope.add_argument('--audit', action='store_true', help='Audit existing and ignored files too; never migrate automatically')
    guard = commands.add_parser('guard', help='Enable, inspect or remove the global Git commit gate')
    guard.add_argument('action', choices=('install', 'status', 'remove'))
    guard.add_argument('--project', type=Path, default=Path.cwd())
    hook = commands.add_parser('git-hook', help=argparse.SUPPRESS)
    hook.add_argument('event')
    hook.add_argument('arguments', nargs=argparse.REMAINDER)
    update = commands.add_parser('update')
    update.add_argument('--source', default=DEFAULT_SOURCE)
    update.add_argument('--ref', default='main', help='Approved Git branch, tag or commit SHA')
    update.add_argument('--only', help='Shared components; default is the already installed selection')
    sync = commands.add_parser('sync', help='Fetch and apply the full machine setup, including new runtimes')
    sync.add_argument('--source', default=DEFAULT_SOURCE)
    sync.add_argument('--ref', default='main', help='Approved Git branch, tag or commit SHA')
    sync.add_argument('--only', help='Default: all current defaults plus previously installed optional components')
    sync.add_argument('--dry-run', action='store_true', help='Fetch and preview without installing packages or changing client configuration')
    commands.add_parser('rollback')
    contribute = commands.add_parser('contribute')
    contribute.add_argument('name')
    contribute.add_argument('--checkout', type=Path, required=True)
    contribute.add_argument('--new-custom', action='store_true', help='Confirm this is your own newly authored custom skill')
    args = parser.parse_args()
    hub = Hub(args.home)
    if args.command == 'status':
        hub.status()
    elif args.command == 'repair-discovery':
        hub.repair_discovery(args.apply)
    elif args.command == 'search':
        library.search(hub, args.query, args.limit, args.refresh)
    elif args.command == 'library':
        if args.private and not args.checkout:
            parser.error('--private requires --checkout')
        library.bind(hub, args.checkout, args.private) if args.checkout else library.locations(hub)
    elif args.command == 'check-project':
        library.check(hub, args.project, args.base, args.audit)
    elif args.command == 'guard':
        if args.action == 'install':
            library.install_guard(hub)
        elif args.action == 'remove':
            library.remove_guard(hub)
        else:
            library.guard_status(hub, args.project)
    elif args.command == 'git-hook':
        library.dispatch(hub, args.event, args.arguments)
    else:
        with operation_lock(hub.home):
            if args.command == 'update':
                hub.update(args.source, args.ref, args.only)
            elif args.command == 'sync':
                hub.sync(args.source, args.ref, args.only, args.dry_run)
            elif args.command == 'rollback':
                hub.rollback()
            else:
                hub.contribute(args.name, args.checkout, args.new_custom)


if __name__ == '__main__':
    sys.modules.setdefault('hub', sys.modules[__name__])
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        print('ERROR:', exc, file=sys.stderr)
        sys.exit(1)
