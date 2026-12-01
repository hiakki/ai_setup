"""Bounded outsider advice; Claude has public web tools, never project tools."""
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time
import tomllib
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from learning_agents import _cli_prefix, _endpoint, _NoRedirect, _remaining, _request

INPUT_LIMIT = 512 * 1024
OUTPUT_LIMIT = 1024 * 1024


def validate_profile(profile):
    allowed = {'driver', 'model', 'base_url', 'api_key_env', 'max_tokens', 'auth_mode'}
    if not isinstance(profile, dict) or set(profile) - allowed:
        raise ValueError('Unsupported profile fields; use api_key_env for credentials')
    if profile.get('driver') not in ('codex', 'claude', 'openai'):
        raise ValueError('Supported drivers: codex, claude, openai')
    if 'auth_mode' in profile and (profile['driver'] != 'claude' or profile['auth_mode'] not in ('subscription', 'api')):
        raise ValueError('Claude auth_mode must be subscription or api')
    if 'model' in profile and (not isinstance(profile['model'], str) or not profile['model'].strip()):
        raise ValueError('model must be a nonempty string')
    if 'api_key_env' in profile and (not isinstance(profile['api_key_env'], str)
                                   or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', profile['api_key_env'])):
        raise ValueError('api_key_env must name an environment variable')
    tokens = profile.get('max_tokens', 4096)
    if type(tokens) is not int or not 1 <= tokens <= 16384:
        raise ValueError('max_tokens must be 1..16384')
    if profile['driver'] == 'openai':
        if not profile.get('model'):
            raise ValueError('HTTP profile needs a model identifier')
        _endpoint(profile.get('base_url'))
    elif any(key in profile for key in ('base_url', 'api_key_env', 'max_tokens')):
        raise ValueError('Endpoint, token and key settings require driver=openai')
    return profile


def claude_environment(profile):
    """Select billing deliberately, without modifying the parent or user secrets."""
    environment = dict(os.environ)
    if profile.get('auth_mode', 'subscription') == 'subscription':
        for key in ('ANTHROPIC_API_KEY', 'ANTHROPIC_AUTH_TOKEN', 'ANTHROPIC_BASE_URL',
                    'CLAUDE_CODE_USE_BEDROCK', 'CLAUDE_CODE_USE_VERTEX', 'CLAUDE_CODE_USE_FOUNDRY',
                    'ANTHROPIC_AWS_API_KEY', 'ANTHROPIC_AWS_BASE_URL'):
            environment.pop(key, None)
    return environment


def _process(argv, cwd, prompt, deadline, *, env=None):
    """No shell interpolation or long/private prompt on the command line."""
    with tempfile.TemporaryFile() as stdin, tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        stdin.write(prompt.encode('utf-8')); stdin.seek(0)
        process = subprocess.Popen(argv, cwd=cwd, stdin=stdin, stdout=stdout, stderr=stderr,
                                   start_new_session=os.name != 'nt', env=env)
        try:
            while process.poll() is None:
                _remaining(deadline)
                if os.fstat(stdout.fileno()).st_size + os.fstat(stderr.fileno()).st_size > OUTPUT_LIMIT:
                    raise ValueError('CLI output exceeds limit')
                time.sleep(min(.05, _remaining(deadline)))
            _remaining(deadline)
            if os.fstat(stdout.fileno()).st_size + os.fstat(stderr.fileno()).st_size > OUTPUT_LIMIT:
                raise ValueError('CLI output exceeds limit')
            stdout.seek(0)
            return process.returncode, stdout.read(OUTPUT_LIMIT).decode('utf-8', errors='replace')
        finally:
            if process.poll() is None:
                if os.name == 'nt':
                    subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
                    if process.poll() is None:
                        process.kill()
                else:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass  # Child exited after the poll; reap it below.
                process.wait(timeout=5)


def _codex_model(profile):
    # Ignore customizations/MCP/hooks but preserve the normal model choice and auth.
    # A custom provider needs an explicit HTTP profile; silently changing it is unsafe.
    config = Path(os.environ.get('CODEX_HOME', str(Path.home() / '.codex'))) / 'config.toml'
    settings = {}
    if config.exists():
        if config.stat().st_size > OUTPUT_LIMIT:
            raise ValueError('Codex config is unexpectedly large')
        settings = tomllib.loads(config.read_text(encoding='utf-8'))
    if settings.get('model_provider', 'openai') != 'openai' or settings.get('profile'):
        raise ValueError('Custom Codex provider/profile needs an explicit HTTP collaboration profile')
    model = profile.get('model') or settings.get('model')
    if model is not None and not isinstance(model, str):
        raise ValueError('Invalid configured Codex model')
    return model


def _claude_model(profile):
    """Preserve model preference without restoring hooks, plugins or memories."""
    model = profile.get('model') or os.environ.get('ANTHROPIC_MODEL')
    if not model:
        root = Path(os.environ.get('CLAUDE_CONFIG_DIR') or str(Path.home() / '.claude'))
        settings = root / 'settings.json'
        if settings.exists():
            if settings.stat().st_size > OUTPUT_LIMIT:
                raise ValueError('Claude settings are unexpectedly large')
            document = json.loads(settings.read_text(encoding='utf-8'))
            if not isinstance(document, dict):
                raise ValueError('Claude settings must be an object')
            model = document.get('model')
    if model is not None and (not isinstance(model, str) or not model.strip()
                              or any(character in model for character in ('\0', '\r', '\n'))):
        raise ValueError('Invalid configured Claude model')
    return model


def _command(profile, prefix, workspace, *, legacy_claude=False):
    if profile['driver'] == 'codex':
        argv = prefix + ['exec', '--json', '--ephemeral', '--ignore-user-config', '--ignore-rules',
            '--sandbox', 'read-only', '--skip-git-repo-check', '-C', str(workspace),
            '--disable', 'shell_tool', '--disable', 'unified_exec', '--disable', 'hooks',
            '--disable', 'shell_snapshot', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0']
        model = _codex_model(profile)
        if model:
            argv += ['--model', model]
        return argv + ['-']
    argv = prefix + ['-p', '--output-format', 'stream-json', '--verbose',
        '--tools', 'WebSearch,WebFetch', '--allowedTools', 'WebSearch,WebFetch', '--max-turns', '8',
        '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}', '--disable-slash-commands',
        '--no-session-persistence', '--permission-mode', 'dontAsk']
    if legacy_claude:
        # Verified in the pinned 2.1.83 provider source: empty sources excludes
        # user/project/local settings; managed policy still applies. Exclude
        # ordinary memory and hooks too, matching current safe-mode intent.
        argv += ['--setting-sources', '', '--settings', json.dumps({
            'disableAllHooks': True, 'claudeMdExcludes': ['**'], 'enabledPlugins': {}})]
    else:
        argv += ['--safe-mode']
    model = _claude_model(profile)
    if model:
        argv += ['--model', model]
    return argv


def _parse_cli(driver, raw):
    try:
        parsed = json.loads(raw)
        events = [parsed] if isinstance(parsed, dict) else []
    except ValueError:
        events = []
        for line in raw.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue  # Human diagnostics are not response content.
            if isinstance(event, dict):
                events.append(event)
    if driver == 'claude':
        event = next((item for item in reversed(events) if item.get('type') == 'result'), {})
        text = event.get('result')
        success = event.get('subtype') == 'success' and not event.get('is_error') and isinstance(text, str) and bool(text.strip())
        models = event.get('modelUsage', {})
        result = {'success': bool(success), 'text': text if success else '', 'usage': event.get('usage'),
                  'model': next(iter(models)) if isinstance(models, dict) and len(models) == 1 else 'configured-client'}
        # Keep proof of tool exposure/use, not private tool arguments or page bodies.
        initialization = next((item for item in events if item.get('type') == 'system'
                               and item.get('subtype') == 'init'), {})
        result['available_tools'] = initialization.get('tools', [])
        calls = {}
        errors = 0
        for item in events:
            message = item.get('message')
            if not isinstance(message, dict) or not isinstance(message.get('content'), list):
                continue
            for block in message['content']:
                if not isinstance(block, dict):
                    continue
                if block.get('type') == 'tool_use' and isinstance(block.get('name'), str):
                    name = block['name']
                    calls[name] = calls.get(name, 0) + 1
                if block.get('type') == 'tool_result' and block.get('is_error'):
                    errors += 1
        result['tool_calls'] = calls
        result['tool_errors'] = errors
        if not success and event.get('is_error'):
            status = event.get('api_error_status')
            detail = text.lower() if isinstance(text, str) else ''
            if 'credit balance is too low' in detail or 'insufficient credits' in detail:
                reason = 'insufficient provider credits'
            elif status in (401, 403):
                reason = 'authentication or access denied'
            elif status == 429:
                reason = 'provider rate or usage limit'
            else:
                reason = 'provider or client error'
            result['error'] = 'Claude request failed: ' + reason
            if type(status) is int and 400 <= status <= 599:
                result['error'] += f' (HTTP {status})'
        return result
    failed = any(event.get('type') in ('turn.failed', 'error') for event in events)
    complete = next((event for event in reversed(events) if event.get('type') == 'turn.completed'), None)
    texts = [event['item'].get('text') for event in events if event.get('type') == 'item.completed'
             and isinstance(event.get('item'), dict) and event['item'].get('type') == 'agent_message']
    text = texts[-1] if texts else ''
    success = not failed and complete is not None and isinstance(text, str) and bool(text.strip())
    return {'success': success, 'text': text if success else '', 'usage': complete.get('usage') if complete else None}


def _cli(profile, prompt, deadline):
    executable = shutil.which(profile['driver'])
    if not executable:
        raise ValueError('Requested CLI is not installed/on PATH')
    prefix = _cli_prefix(executable)
    environment = claude_environment(profile) if profile['driver'] == 'claude' else None
    with tempfile.TemporaryDirectory(prefix='ai-collaborate-') as temporary:
        workspace = Path(temporary).resolve()
        help_args = ['exec', '--help'] if profile['driver'] == 'codex' else ['--help']
        code, help_text = _process(prefix + help_args, workspace, '', deadline, env=environment)
        required = (['--ignore-user-config', '--ignore-rules', '--ephemeral', '--sandbox'] if profile['driver'] == 'codex'
                    else ['--tools', '--strict-mcp-config', '--no-session-persistence'])
        if code or any(flag not in help_text for flag in required):
            raise ValueError('Installed CLI lacks required isolation flags; update the client or use HTTP')
        _, version = _process(prefix + ['--version'], workspace, '', deadline, env=environment)
        legacy_claude = profile['driver'] == 'claude' and '--safe-mode' not in help_text
        if legacy_claude and (not re.search(r'\b2\.1\.83\b', version)
                              or any(flag not in help_text for flag in ('--setting-sources', '--settings'))):
            raise ValueError('Installed CLI lacks required isolation flags; update the client or use HTTP')
        argv = _command(profile, prefix, workspace, legacy_claude=legacy_claude)
        if profile['driver'] == 'claude' and profile.get('auth_mode', 'subscription') == 'subscription':
            auth_code, auth_text = _process(prefix + ['auth', 'status', '--json'], workspace, '', deadline, env=environment)
            auth = json.loads(auth_text)
            if auth_code or not auth.get('loggedIn') or auth.get('authMethod') != 'claude.ai':
                raise ValueError('Claude subscription login is unavailable to the consultation CLI. '
                                 'Run claude auth login --claudeai; API billing fallback is disabled.')
        code, raw = _process(argv, workspace, prompt, deadline, env=environment)
        result = _parse_cli(profile['driver'], raw)
        if code:
            result.update(success=False, text='')
            result.setdefault('error', f'{profile["driver"]} exited {code}; check client login/configuration')
        result['version'] = version.strip()[:200]
        if profile['driver'] == 'claude':
            result['authentication'] = profile.get('auth_mode', 'subscription')
        result['controls'] = ('claude-2.1.83-web-only' if legacy_claude else
                              'codex-read-only' if profile['driver'] == 'codex' else 'claude-safe-mode-web-only')
        if profile['driver'] == 'codex':
            result['model'] = argv[argv.index('--model') + 1] if '--model' in argv else 'provider-default'
        elif result.get('model') == 'configured-client' and '--model' in argv:
            result['model'] = argv[argv.index('--model') + 1]
        if not result['success']:
            result.setdefault('error', 'Client did not return a completed text response; check login, limits and model availability')
        return result


def _http(profile, prompt, deadline):
    headers = {'Content-Type': 'application/json'}
    secret = os.environ.get(profile.get('api_key_env', ''), '')
    if profile.get('api_key_env') and not secret:
        raise ValueError('Configured credential environment variable is unset')
    if secret:
        headers['Authorization'] = 'Bearer ' + secret
    payload = json.dumps({'model': profile['model'], 'messages': [{'role': 'user', 'content': prompt}],
                          'max_tokens': profile.get('max_tokens', 4096), 'stream': False}).encode()
    raw = _request(build_opener(_NoRedirect()), Request(_endpoint(profile['base_url']), data=payload,
                                                     headers=headers, method='POST'), deadline)
    if len(raw) > OUTPUT_LIMIT:
        raise ValueError('HTTP response exceeds limit')
    body = json.loads(raw)
    choice = body['choices'][0]
    message = choice['message']
    content = message.get('content')
    if choice.get('finish_reason') != 'stop' or message.get('tool_calls') or not isinstance(content, str) or not content.strip():
        raise ValueError('HTTP reviewer must return completed text without tool calls')
    return {'success': True, 'text': content, 'usage': body.get('usage'), 'model': body.get('model', profile['model'])}


def request(profile, prompt, timeout):
    """Return a second opinion; never a verdict of verified correctness."""
    result = {'success': False, 'text': ''}
    try:
        validate_profile(profile)
        if not isinstance(prompt, str) or not prompt.strip() or len(prompt.encode('utf-8')) > INPUT_LIMIT:
            raise ValueError('Prompt must be nonempty and no larger than 512 KiB')
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or not 0 < timeout <= 900:
            raise ValueError('timeout must be 0..900 seconds')
        deadline = time.monotonic() + timeout
        result = _http(profile, prompt, deadline) if profile['driver'] == 'openai' else _cli(profile, prompt, deadline)
    except HTTPError as exc:
        result['error'] = f'HTTP status {exc.code}'
    except (TimeoutError, subprocess.TimeoutExpired):
        result['error'] = 'Reviewer deadline exceeded'
    except ValueError as exc:
        # Own validation messages contain no provider body or credentials.
        result['error'] = str(exc) if type(exc) is ValueError else 'Invalid provider response/configuration'
    except (OSError, KeyError, TypeError, IndexError, AttributeError) as exc:
        result['error'] = 'Reviewer failed: ' + type(exc).__name__
    key_env = profile.get('api_key_env', '') if isinstance(profile, dict) else ''
    secret = os.environ.get(key_env, '') if isinstance(key_env, str) else ''
    if secret:
        result = json.loads(json.dumps(result).replace(json.dumps(secret)[1:-1], '[REDACTED]'))
    return result
