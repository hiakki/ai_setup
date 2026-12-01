"""Optional pinned Handy desktop dictation; installation never starts recording."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import plistlib
import re
import shutil
import tarfile
import tempfile

from setup import ROOT, run
from runtime import download
from quality_runtime import write_launcher


def platform_key(windows):
    system = 'Windows' if windows else platform.system()
    arch = {'arm64': 'arm64', 'aarch64': 'arm64', 'x86_64': 'x64', 'AMD64': 'x64'}.get(platform.machine())
    family = {'Darwin': 'macos', 'Linux': 'linux', 'Windows': 'windows'}.get(system)
    if not family or not arch or (windows and arch != 'x64'):
        raise ValueError('Voice supports macOS/Linux ARM64 or x64 and native Windows x64')
    return family + '-' + arch


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def fetch_checked(url, destination, expected):
    if not re.fullmatch('[0-9a-f]{64}', expected):
        raise ValueError('Voice download requires an exact SHA256 pin')
    temporary = destination.with_name(destination.name + '.download')
    try:
        download(url, temporary)
        if digest(temporary) != expected:
            raise ValueError('Voice download checksum mismatch; destination preserved')
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def extract_mac(archive, destination):
    destination.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as bundle:
        members = bundle.getmembers()
        if sum(m.size for m in members) > 1024 * 1024 * 1024:
            raise ValueError('Handy archive exceeds expanded size limit')
        for member in members:
            path = PurePosixPath(member.name)
            if path.is_absolute() or '..' in path.parts or not path.parts or path.parts[0] != 'Handy.app':
                raise ValueError('Unsafe Handy archive member')
        # Python's data filter also rejects escaping symlinks, hard links and device files.
        bundle.extractall(destination, members=members, filter='data')


def unpack(archive, destination, key, version):
    if key.startswith('macos'):
        extract_mac(archive, destination)
        app = destination / 'Handy.app'
        with (app / 'Contents/Info.plist').open('rb') as stream:
            if plistlib.load(stream).get('CFBundleShortVersionString') != version:
                raise ValueError('Handy app version does not match manifest')
        return app / 'Contents/MacOS/Handy'
    if key.startswith('windows'):
        # Administrative extraction creates a private runnable layout, not a machine-wide install.
        run(['msiexec.exe', '/a', str(archive), '/qn', 'TARGETDIR=' + str(destination)], timeout=180)
        binaries = [p for p in destination.rglob('*.exe') if p.name.lower() == 'handy.exe']
        if len(binaries) != 1:
            raise ValueError('Expected one Handy executable in MSI layout')
        return binaries[0]
    destination.mkdir(parents=True, exist_ok=True)
    binary = destination / 'Handy.AppImage'
    shutil.copy2(archive, binary)
    binary.chmod(0o755)
    return binary


def data_directory(i, key):
    if key.startswith('macos'):
        return i.home / 'Library/Application Support/com.pais.handy'
    if key.startswith('windows'):
        return Path(i.env['APPDATA']) / 'com.pais.handy'
    base = i.home / '.local/share'
    if i.home == Path.home().resolve():
        base = Path(os.environ.get('XDG_DATA_HOME', str(base)))
    return base / 'com.pais.handy'


def seed_settings(i, folder):
    path = folder / 'settings_store.json'
    i.safe(path)
    if path.exists():
        print('Preserving existing Handy preferences; check model and shortcut in the app.')
        return
    folder.mkdir(parents=True, exist_ok=True)
    # Upstream salvages missing fields from defaults. Do not mark onboarding complete:
    # microphone/accessibility permissions remain an explicit OS/user action.
    settings = {'bindings': {}, 'selected_model': i.manifest['voice']['model']['id'], 'onboarding_completed': False,
                'selected_language': 'auto', 'spoken_languages': ['hi', 'en'],
                'translate_to_english': False, 'always_on_microphone': False,
                'auto_submit': False, 'post_process_enabled': False,
                'autostart_enabled': False, 'update_checks_enabled': False,
                'start_hidden': False, 'shortcut_activation': 'hold_or_toggle'}
    with path.open('x', encoding='utf-8') as stream:
        json.dump({'settings': settings}, stream, indent=2)
        stream.write('\n')
    path.chmod(0o600)
    # Mutable app settings are intentionally not in the managed fingerprint inventory.


def selection(i):
    spec = i.manifest['voice']
    if not re.fullmatch(r'\d+\.\d+\.\d+', spec['version']):
        raise ValueError('Voice requires an exact release version')
    key = platform_key(i.windows)
    asset = spec['platforms'][key]
    if not re.fullmatch(r'[A-Za-z0-9_.-]+', asset['asset']):
        raise ValueError('Unsafe voice release asset name')
    root = i.home / '.local/share/ai-setup' / ('handy-' + spec['version'] + '-' + key)
    return spec, key, asset, root


def install(i):
    spec, key, asset, root = selection(i)
    i.owned(root)
    i.owned(i.bin / ('ai-dictate.cmd' if i.windows else 'ai-dictate'))
    if not root.exists():
        root.parent.mkdir(parents=True, exist_ok=True)
        if shutil.disk_usage(root.parent).free < spec['model']['size'] + 2 * 1024 ** 3:
            raise ValueError('Voice installation needs model size plus 2 GiB free for app and staging')
        with tempfile.TemporaryDirectory(prefix='voice-install-', dir=root.parent) as tmp:
            stage = Path(tmp)
            archive = stage / asset['asset']
            url = f'https://github.com/cjpais/Handy/releases/download/v{spec["version"]}/{asset["asset"]}'
            fetch_checked(url, archive, asset['sha256'])
            payload = stage / 'payload'
            binary = unpack(archive, payload, key, spec['version'])
            if not binary.is_file():
                raise ValueError('Handy executable is missing')
            receipt = {'version': spec['version'], 'platform': key, 'sha256': asset['sha256'],
                       'binary': binary.relative_to(payload).as_posix()}
            (payload / 'release.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
            payload.rename(root)
        i.remember(root)
    receipt = json.loads((root / 'release.json').read_text(encoding='utf-8'))
    if any(receipt.get(k) != v for k, v in {'version': spec['version'], 'platform': key, 'sha256': asset['sha256']}.items()):
        raise ValueError('Handy release provenance mismatch')
    binary = root / receipt['binary']
    if not binary.resolve().is_relative_to(root.resolve()) or not binary.is_file():
        raise ValueError('Invalid Handy binary path')
    folder = data_directory(i, key)
    model = spec['model']
    if (model['filename'] != 'Qwen3-ASR-1.7B-Q8_0.gguf'
            or not re.fullmatch(r'https://huggingface\.co/handy-computer/Qwen3-ASR-1\.7B-gguf/resolve/[0-9a-f]{40}/Qwen3-ASR-1\.7B-Q8_0\.gguf', model['url'])
            or model['id'] != 'handy-computer/Qwen3-ASR-1.7B-gguf/' + model['filename']):
        raise ValueError('Unexpected voice model source')
    model_path = folder / 'models' / model['filename']
    i.safe(model_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    if model_path.exists():
        if digest(model_path) != model['sha256']:
            raise ValueError('Preserving different existing Handy model; inspect before replacing it')
    else:
        if shutil.disk_usage(model_path.parent).free < model['size'] + 512 * 1024 ** 2:
            raise ValueError('Not enough free space for the speech model and download headroom')
        fetch_checked(model['url'], model_path, model['sha256'])
    seed_settings(i, folder)
    i.install_skill(ROOT / 'custom/skills', {'path': 'speech-to-task', 'name': 'speech-to-task'})
    guide = (ROOT / 'config/SPEECH_TO_TASK.md').read_text(encoding='utf-8')
    for path in (i.home / '.codex/AGENTS.md', i.home / '.claude/CLAUDE.md'):
        i.merge_text(path, guide, 'speech-to-task')
    i.write(i.home / '.local/share/ai-setup/reference/SPEECH_TO_TASK.md', guide)
    if key.startswith('macos'):
        app = root / 'Handy.app'
        i.link(i.home / 'Applications/Handy.app', app)
        argv = ['open', str(app), '--args']
    elif key.startswith('linux'):
        argv = ['env', 'XDG_DATA_HOME=' + str(folder.parent), binary, '--appimage-extract-and-run']
    else:
        argv = [binary]
    write_launcher(i, 'ai-dictate', argv)
    i.state['voice'] = {'manifest': spec, 'platform': key, 'root': str(root),
                        'binary': str(binary), 'model': str(model_path), 'records_on_install': False}
    i.save()
    verify(i)
    print('Handy installed. Run ai-dictate, complete OS permissions, and review the pasted transcript before sending.')


def verify(i):
    spec, key, asset, root = selection(i)
    state = i.state.get('voice', {})
    if state.get('manifest') != spec or state.get('platform') != key or state.get('root') != str(root):
        raise ValueError('Voice selection missing/outdated; run sync --only voice')
    for path in (root, i.bin / ('ai-dictate.cmd' if i.windows else 'ai-dictate'),
                 i.home / '.agents/skills/speech-to-task', i.home / '.claude/skills/speech-to-task'):
        i.owned(path)
        if not path.exists():
            raise ValueError('Missing voice path: ' + str(path))
    if not Path(state['binary']).is_file() or digest(Path(state['model'])) != spec['model']['sha256']:
        raise ValueError('Missing/modified Handy executable or speech model')
    guide = (ROOT / 'config/SPEECH_TO_TASK.md').read_text(encoding='utf-8').strip()
    for path in (i.home / '.codex/AGENTS.md', i.home / '.claude/CLAUDE.md'):
        if guide not in path.read_text(encoding='utf-8'):
            raise ValueError('Missing speech-to-task routing')
