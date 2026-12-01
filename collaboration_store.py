"""Private case evidence and reusable lessons; no project-local state or network sync."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time

from collaboration_agents import _process

LIMIT = 262144
DEFAULT = {'profiles': {'codex': {'driver': 'codex'}, 'claude': {'driver': 'claude'}},
           'routes': {'codex': 'claude'}, 'timeout': 120}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def read(path):
    path = Path(path)
    if path.stat().st_size > 4 * 1024 * 1024:
        raise ValueError('Record exceeds 4 MiB')
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value, *, exclusive=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if path.is_symlink():
        raise ValueError('State file must not be a symlink')
    if exclusive and path.exists():
        raise ValueError('Record already exists')
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.writing-')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            json.dump(value, handle, indent=2)
            handle.write('\n')
        if exclusive:
            os.link(name, path)
        else:
            os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def identifier(value):
    if not re.fullmatch(r'[a-f0-9]{32}', value):
        raise ValueError('Expected the case or lesson ID printed by ai-collaborate')
    return value


def case_path(root, case):
    return Path(root) / 'cases' / (identifier(case) + '.json')


def read_case(root, case):
    return read(case_path(root, case))


@contextlib.contextmanager
def lock(root, name):
    path = Path(root) / (name + '.lock')
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise ValueError('Another operation holds ' + str(path) + '; inspect before removing a stale lock') from exc
    try:
        os.close(fd)
        yield
    finally:
        path.unlink(missing_ok=True)


def config(root):
    path = Path(root) / 'config.json'
    return read(path) if path.exists() else json.loads(json.dumps(DEFAULT))


def text_file(path, *, max_bytes=65536):
    path = Path(path)
    names = [part.lower() for part in path.parts]
    if any(part in ('.git', '.ssh', '.aws', '.codex', '.claude') for part in names):
        raise ValueError('Credential/configuration directories cannot enter a review packet')
    if (path.name.lower().startswith('.env') or path.suffix.lower() in ('.pem', '.key', '.p12', '.pfx')
            or any(word in path.name.lower() for word in ('credential', 'secrets', 'id_rsa', 'id_ed25519'))):
        raise ValueError('Secret-like files cannot enter a review packet')
    if path.is_symlink() or not path.is_file() or path.stat().st_size > max_bytes:
        raise ValueError('Expected a bounded regular text file: ' + str(path))
    text = path.read_text(encoding='utf-8')
    if '\0' in text:
        raise ValueError('Binary content cannot enter a review packet')
    assert_no_secrets(text)
    return text


def assert_no_secrets(text):
    patterns = (r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
                r'(?i)Bearer\s+[A-Za-z0-9._~+/=-]{12,}',
                r'\b(?:sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16})\b',
                r'(?i)(?:api_key|password|secret|access_token)\s*[=:]\s*["\']?[A-Za-z0-9_+/=-]{16,}')
    if any(re.search(pattern, text) for pattern in patterns):
        raise ValueError('Potential credential in selected material; prepare sanitized evidence first')


def selected_path(project, name):
    path = Path(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name or ':' in name or not name:
        raise ValueError('Select relative paths inside the project')
    target = project
    for part in path.parts:
        target = target / part
        if target.is_symlink():
            raise ValueError('Selected paths cannot traverse symlinks')
    if not target.resolve().is_relative_to(project):
        raise ValueError('Selected path escapes project')
    return target


def snapshot(project, names):
    project = Path(project).resolve(strict=True)
    if not 1 <= len(names) <= 30 or len(set(names)) != len(names):
        raise ValueError('Select 1..30 distinct relevant files')
    files = {}
    for name in names:
        path = selected_path(project, name)
        content = text_file(path)
        files[name] = {'sha256': hashlib.sha256(content.encode()).hexdigest(), 'content': content}
    revision, diff = 'unversioned', ''
    try:
        code, output = _process(['git', '-C', str(project), 'rev-parse', 'HEAD'], project, '', time.monotonic() + 5)
        if code == 0:
            revision = output.strip()
            code, output = _process(['git', '--literal-pathspecs', '-C', str(project), 'diff',
                                     '--no-ext-diff', '--no-textconv', 'HEAD', '--', *names],
                                    project, '', time.monotonic() + 10)
            if code:
                raise ValueError('Could not capture selected Git changes')
            diff = output
    except FileNotFoundError:
        revision = 'git-unavailable'
    value = {'project': str(project), 'revision': revision, 'files': files, 'diff': diff}
    if len(json.dumps(value).encode()) > LIMIT:
        raise ValueError('Selected source and diff exceed packet limit; narrow the scope')
    assert_no_secrets(diff)
    return value


def current(case):
    return snapshot(case['project'], case['files'])


def lesson_path(root, lesson):
    return Path(root) / 'lessons' / (identifier(lesson) + '.json')


def lessons(root):
    directory = Path(root) / 'lessons'
    records = [read(path) for path in sorted(directory.glob('*.json'))]
    superseded = {record['supersedes'] for record in records if record.get('supersedes')}
    return [record for record in records if record['id'] not in superseded]
