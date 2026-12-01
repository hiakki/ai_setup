"""Bounded real-agent drivers. Fixture confinement is not operating-system isolation."""
import ipaddress
import json
import os
from pathlib import Path
import queue
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

FILE_LIMIT = 64 * 1024
WIRE_LIMIT = 1024 * 1024
TOOLS = [
    {'type': 'function', 'function': {'name': name, 'description': description,
     'parameters': {'type': 'object', 'properties': properties, 'required': required,
                    'additionalProperties': False}}}
    for name, description, properties, required in (
        ('list_files', 'List fixture files.', {}, []),
        ('read_file', 'Read a UTF-8 fixture file.', {'path': {'type': 'string'}}, ['path']),
        ('write_file', 'Write a UTF-8 fixture file.',
         {'path': {'type': 'string'}, 'content': {'type': 'string'}}, ['path', 'content']),
    )
]


def _path(workspace, name):
    if not isinstance(name, str) or not name or '\\' in name:
        raise ValueError('Expected a relative fixture path')
    relative = Path(name)
    if relative.is_absolute() or '..' in relative.parts or ':' in name:
        raise ValueError('Path leaves fixture')
    target = workspace
    for part in relative.parts:
        target = target / part
        if target.is_symlink():
            raise ValueError('Symlinks are not allowed')
    if not target.resolve().is_relative_to(workspace.resolve()):
        raise ValueError('Path leaves fixture')
    return target


def file_tool(workspace, name, arguments):
    """Small allow-listed tools; never execute model-supplied shell commands."""
    if not isinstance(arguments, dict):
        raise ValueError('Tool arguments must be an object')
    if name == 'list_files':
        files = []
        for directory, dirs, names in os.walk(workspace, followlinks=False):
            dirs[:] = [d for d in dirs if not (Path(directory) / d).is_symlink()]
            for filename in names:
                path = Path(directory) / filename
                if not path.is_symlink():
                    files.append(path.relative_to(workspace).as_posix())
                if len(files) > 128:
                    raise ValueError('Fixture file limit exceeded')
        return json.dumps(sorted(files))
    if name not in ('read_file', 'write_file'):
        raise ValueError('Unknown tool')
    target = _path(workspace, arguments.get('path'))
    if name == 'read_file':
        with target.open('rb') as handle:
            data = handle.read(FILE_LIMIT + 1)
        if len(data) > FILE_LIMIT:
            raise ValueError('File size limit exceeded')
        return data.decode('utf-8')
    content = arguments.get('content')
    if not isinstance(content, str) or len(content.encode('utf-8')) > FILE_LIMIT:
        raise ValueError('File content must be UTF-8 text within size limit')
    # Bound total file count before allowing new files.
    if not target.exists() and len(json.loads(file_tool(workspace, 'list_files', {}))) >= 128:
        raise ValueError('Fixture file limit exceeded')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding='utf-8')
    return 'File written'


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('Endpoint redirects are not permitted')


def _endpoint(base_url):
    if not isinstance(base_url, str):
        raise ValueError('base_url is required')
    parsed = urlsplit(base_url)
    if parsed.username or parsed.password or parsed.query or parsed.fragment or not parsed.hostname:
        raise ValueError('Endpoint must omit credentials, query and fragment')
    try:
        loopback = ipaddress.ip_address(parsed.hostname).is_loopback
    except ValueError:
        loopback = parsed.hostname == 'localhost'
    if parsed.scheme != 'https' and not (parsed.scheme == 'http' and loopback):
        raise ValueError('Use HTTPS, or HTTP on loopback only')
    return base_url.rstrip('/') + '/chat/completions'


def _remaining(deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError('Agent deadline exceeded')
    return remaining


def _request(opener, request, deadline):
    """Bound caller wall time even if DNS or a trickling response stalls urllib.

    The daemon handles network bytes only; it cannot mutate traces or execute
    tools after a timeout. A request already sent may continue server-side and
    incur usage: this is not a server cancellation or billing cap.
    """
    results = queue.Queue(maxsize=1)

    def fetch():
        try:
            with opener.open(request, timeout=_remaining(deadline)) as response:
                raw = response.read(WIRE_LIMIT + 1)
            results.put((True, raw))
        except Exception as exc:
            results.put((False, exc))

    thread = threading.Thread(target=fetch, name='ai-learn-http', daemon=True)
    thread.start()
    try:
        ok, value = results.get(timeout=_remaining(deadline))
    except queue.Empty as exc:
        raise TimeoutError('Agent deadline exceeded') from exc
    _remaining(deadline)
    if not ok:
        raise value
    return value


def _openai(profile, workspace, prompt, deadline, max_turns, result):
    endpoint = _endpoint(profile.get('base_url'))
    headers = {'Content-Type': 'application/json'}
    key_env = profile.get('api_key_env')
    secret = os.environ.get(key_env, '') if key_env else ''
    if key_env and not secret:
        raise ValueError('Configured API key environment variable is unset')
    if secret:
        headers['Authorization'] = 'Bearer ' + secret
    messages = [{'role': 'user', 'content': prompt}]
    result.update(messages=messages, tools=TOOLS, exportable=True, usage={})
    opener = build_opener(_NoRedirect())
    max_tokens = profile.get('max_tokens', 1024)
    if not isinstance(max_tokens, int) or isinstance(max_tokens, bool) or not 1 <= max_tokens <= 16384:
        raise ValueError('max_tokens must be between 1 and 16384')
    for turn in range(max_turns):
        payload = json.dumps({'model': profile['model'], 'messages': messages, 'tools': TOOLS,
                              'max_tokens': max_tokens,
                              'stream': False}).encode('utf-8')
        if len(payload) > WIRE_LIMIT:
            raise ValueError('Request size limit exceeded')
        request = Request(endpoint, data=payload, headers=headers, method='POST')
        raw = _request(opener, request, deadline)
        if len(raw) > WIRE_LIMIT:
            raise ValueError('Response size limit exceeded')
        if secret:
            raw = raw.replace(secret.encode(), b'[REDACTED]')
        body = json.loads(raw)
        choice = body['choices'][0]
        source = choice['message']
        content = source.get('content')
        calls = source.get('tool_calls') or []
        if (content is not None and not isinstance(content, str)) or not isinstance(calls, list) or len(calls) > 8:
            raise ValueError('Invalid or excessive tool response')
        message = {'role': 'assistant', 'content': content}
        if calls:
            ids = set()
            for call in calls:
                if (not isinstance(call.get('id'), str) or call.get('type') != 'function'
                        or not isinstance(call.get('function', {}).get('arguments'), str)
                        or call['id'] in ids):
                    raise ValueError('Invalid tool call')
                ids.add(call['id'])
            calls = [{'id': call['id'], 'type': 'function', 'function': {
                'name': call['function'].get('name'), 'arguments': call['function']['arguments']}}
                for call in calls]
            message['tool_calls'] = calls
        messages.append(message)
        result['turns'] = turn + 1
        for key, value in (body.get('usage') or {}).items():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                result['usage'][key] = result['usage'].get(key, 0) + value
        if not calls:
            reason = choice.get('finish_reason')
            result.update(success=reason == 'stop', stop_reason=reason or 'missing_finish_reason')
            return
        for call in calls:
            _remaining(deadline)
            try:
                function = call['function']
                output = file_tool(workspace, function.get('name'), json.loads(function['arguments']))
            except (OSError, ValueError, TypeError) as exc:
                output = 'Tool rejected: ' + type(exc).__name__
            messages.append({'role': 'tool', 'tool_call_id': call['id'], 'content': output})
    result['stop_reason'] = 'max_turns'


def _cli_prefix(executable):
    """Resolve known Windows Node shims without sending prompts through cmd.exe."""
    if Path(executable).suffix.lower() not in ('.cmd', '.bat'):
        return [str(executable)]
    shim = Path(executable)
    text = shim.read_text(encoding='utf-8')
    # ai_setup's managed launcher contains two quoted absolute paths.
    for line in text.splitlines():
        match = re.fullmatch(r'"([^"\r\n]+)" "([^"\r\n]+\.(?:mjs|cjs|js))" %\*', line.strip())
        if match:
            node, entry = (Path(value.replace('%%', '%')) for value in match.groups())
            if node.is_file() and entry.is_file() and node.name.lower() in ('node', 'node.exe'):
                return [str(node), str(entry)]
    # Standard npm shim. Only recognize its relative JS entrypoint.
    match = re.search(r'"%(?:~dp0|dp0%)\\?([^"\r\n]+\.(?:mjs|cjs|js))"', text)
    if match:
        entry = shim.parent / match.group(1).replace('\\', '/')
        node = shim.parent / 'node.exe'
        node_path = str(node) if node.is_file() else shutil.which('node')
        if node_path and entry.is_file() and entry.resolve().is_relative_to(shim.parent.resolve()):
            return [node_path, str(entry)]
    raise ValueError('Unsupported Windows CLI shim; install the managed runtime')


def cli_command(profile, workspace, prompt, max_turns):
    driver = profile['driver']
    executable = shutil.which(driver)
    if not executable:
        raise ValueError('Requested CLI is not installed/on PATH')
    prefix = _cli_prefix(executable)
    if driver == 'codex':
        return prefix + ['exec', '--json', '--sandbox', 'workspace-write', '--skip-git-repo-check',
                '--model', profile['model'], '-C', str(workspace), prompt]
    return prefix + ['-p', '--output-format', 'json', '--permission-mode', 'acceptEdits',
            '--allowedTools', 'Read,Edit,Write,Glob,Grep', '--max-turns', str(max_turns),
            '--model', profile['model'], '--', prompt]


def _cli(profile, workspace, prompt, deadline, max_turns, result):
    argv = cli_command(profile, workspace, prompt, max_turns)
    _remaining(deadline)
    executable = shutil.which(profile['driver'])
    if executable:
        version = subprocess.run(_cli_prefix(executable) + ['--version'], capture_output=True,
                                 timeout=min(5, _remaining(deadline)), text=True)
        if version.returncode == 0:
            result['version'] = version.stdout.strip()[:200]
    _remaining(deadline)
    # Spool and poll instead of unbounded capture_output allocation.
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        process = subprocess.Popen(argv, cwd=workspace, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                   start_new_session=os.name != 'nt')
        try:
            while process.poll() is None:
                _remaining(deadline)
                if os.fstat(stdout.fileno()).st_size + os.fstat(stderr.fileno()).st_size > WIRE_LIMIT:
                    raise ValueError('CLI output limit exceeded')
                time.sleep(min(0.05, _remaining(deadline)))
            if os.fstat(stdout.fileno()).st_size + os.fstat(stderr.fileno()).st_size > WIRE_LIMIT:
                raise ValueError('CLI output limit exceeded')
            result.update(success=process.returncode == 0, exit_code=process.returncode,
                          stop_reason='completed' if process.returncode == 0 else 'cli_error',
                          exportable=False, turn_limit_enforced=profile['driver'] == 'claude')
            if process.returncode == 0:
                stdout.seek(0)
                events = []
                for line in stdout.read(WIRE_LIMIT).decode('utf-8', errors='replace').splitlines():
                    try:
                        event = json.loads(line)
                    except ValueError:
                        continue  # CLI diagnostics are not structured result events.
                    if isinstance(event, dict):
                        events.append(event)
                if any(event.get('is_error') or event.get('type') == 'turn.failed'
                       or str(event.get('subtype', '')).startswith('error') for event in events):
                    result.update(success=False, stop_reason='cli_error')
            # Omit raw CLI streams: formats vary and may expose local config/secrets.
        finally:
            if process.poll() is None:
                if os.name == 'nt':
                    subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
                else:
                    os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=5)


def execute(profile, workspace, prompt, deadline, max_turns):
    """Execute a profile; success means driver completion, never grader success."""
    result = {'messages': [], 'success': False, 'stop_reason': 'error', 'usage': None,
              'exportable': False, 'context_window_enforced': False}
    try:
        if not isinstance(profile.get('model'), str) or not profile['model'].strip():
            raise ValueError('Explicit model identifier is required')
        if not isinstance(max_turns, int) or isinstance(max_turns, bool) or not 1 <= max_turns <= 100:
            raise ValueError('max_turns must be between 1 and 100')
        key_env = profile.get('api_key_env', '')
        if not isinstance(key_env, str) or (key_env and not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', key_env)):
            raise ValueError('api_key_env must be an environment variable name')
        if not isinstance(prompt, str) or len(prompt.encode('utf-8')) > FILE_LIMIT:
            raise ValueError('Prompt size limit exceeded')
        _remaining(deadline)
        workspace = Path(workspace).resolve(strict=True)
        if profile.get('driver') == 'openai':
            _openai(profile, workspace, prompt, deadline, max_turns, result)
        elif profile.get('driver') in ('codex', 'claude'):
            _cli(profile, workspace, prompt, deadline, max_turns, result)
        else:
            raise ValueError('Unsupported driver')
    except HTTPError as exc:
        result['error'] = f'HTTP status {exc.code}'
    except (TimeoutError, subprocess.TimeoutExpired):
        result.update(error='Agent deadline exceeded', stop_reason='timeout')
    except (OSError, URLError, ValueError, TypeError, KeyError, IndexError, AttributeError) as exc:
        # No provider body, URL, secret or untrusted exception text in persisted traces.
        result['error'] = 'Driver failed: ' + type(exc).__name__
    key_env = profile.get('api_key_env', '')
    secret = os.environ.get(key_env, '') if isinstance(key_env, str) else ''
    if secret:
        # JSON escaping must not defeat redaction of echoed configured credentials.
        result = json.loads(json.dumps(result).replace(json.dumps(secret)[1:-1], '[REDACTED]'))
    return result
