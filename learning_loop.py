#!/usr/bin/env python3
"""Explicit, verified agent practice. No automatic training or publication."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import uuid

import learning_agents

try:
    import agent_provider as fixtures
except ModuleNotFoundError:
    from evaluations.quality import agent_provider as fixtures

VERSION = '1.0.0'
IDENTITY = ('driver', 'model', 'artifact', 'revision', 'quantization', 'context_window')
SCOPE = ('Work only inside the supplied synthetic fixture. Do not use external services, '
         'MCP, network, credentials, other projects or publication tools. ')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def load(path):
    path = Path(path)
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError('Record exceeds 16 MiB')
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, value):
    """Exclusive creation: reviews and original evidence are never silently replaced."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')


def sanitize(value, secrets=()):
    text = json.dumps(value)
    for secret in secrets:
        if secret:
            text = text.replace(json.dumps(secret)[1:-1], '[REDACTED]')
    text = re.sub(r'(?i)Bearer\s+[A-Za-z0-9._~+/=-]+', 'Bearer [REDACTED]', text)
    return json.loads(text)


def validate_profile(profile):
    allowed = set(IDENTITY) | {'base_url', 'api_key_env', 'max_tokens'}
    if not isinstance(profile, dict) or set(profile) - allowed:
        raise ValueError('Profile contains unsupported fields; credentials must use api_key_env')
    for key in IDENTITY:
        if not profile.get(key) or str(profile[key]).startswith(('<', 'REPLACE_WITH_')):
            raise ValueError('Set exact profile identity: ' + key)
        if key != 'context_window' and (not isinstance(profile[key], str) or not profile[key].strip()):
            raise ValueError('Profile identity must be a nonempty string: ' + key)
    if profile['driver'] not in ('codex', 'claude', 'openai'):
        raise ValueError('Unsupported driver')
    if type(profile['context_window']) is not int or profile['context_window'] <= 0:
        raise ValueError('context_window must be a positive integer')
    if 'api_key_env' in profile and (not isinstance(profile['api_key_env'], str)
                                   or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', profile['api_key_env'])):
        raise ValueError('api_key_env must be an environment variable name')
    if 'max_tokens' in profile and (type(profile['max_tokens']) is not int or not 1 <= profile['max_tokens'] <= 16384):
        raise ValueError('max_tokens must be an integer in 1..16384')
    if any(key in profile for key in ('api_key', 'token', 'password', 'headers')):
        raise ValueError('Use api_key_env, never embedded credentials')
    if profile['driver'] == 'openai':
        # Validate before persistence, so a rejected credential-bearing URL is never saved.
        learning_agents._endpoint(profile.get('base_url'))
    elif 'base_url' in profile or 'api_key_env' in profile:
        raise ValueError('CLI drivers use installed client configuration; endpoint fields require driver=openai')
    return profile


def run(args):
    if not args.allow_execution:
        raise ValueError('Live execution requires --allow-execution; generated Python is not OS-isolated')
    profile = validate_profile(load(args.profile))
    if not 1 <= args.attempts <= 5 or not 1 <= args.max_turns <= 50 or not 1 <= args.timeout <= 900:
        raise ValueError('Bounds: attempts 1..5, max-turns 1..50, timeout 1..900 seconds per case')
    if not 1 <= args.repetitions <= 20:
        raise ValueError('repetitions must be 1..20')
    cases = list(fixtures.CASES) if args.case == 'all' else [args.case]
    secret = os.environ.get(profile.get('api_key_env', ''), '')
    suite = hashlib.sha256(Path(fixtures.__file__).read_bytes()).hexdigest()
    protocol = {'version': VERSION, 'suite': suite, 'attempts': args.attempts,
                'timeout': args.timeout, 'max_turns': args.max_turns,
                'max_tokens': profile.get('max_tokens', 1024),
                'context_window': profile['context_window'], 'context_label': args.context_label,
                'scope': SCOPE, 'driver_hash': hashlib.sha256(Path(learning_agents.__file__).read_bytes()).hexdigest(),
                'loop_hash': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    paths = []
    root = Path(args.state_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    for case in cases:
        for repetition in range(args.repetitions):
            started = time.monotonic()
            run_id = uuid.uuid4().hex
            directory = root / run_id
            directory.mkdir(mode=0o700)
            record = {'schema': VERSION, 'id': run_id, 'created_at': time.time(),
                      'case': case, 'repetition': repetition, 'split': args.split,
                      'profile': profile, 'protocol': protocol, 'protocol_hash': digest(protocol),
                      'passed': False, 'attempts': []}
            # Workspace removal prevents accidental reuse of candidate changes across runs.
            with tempfile.TemporaryDirectory(prefix='ai-learn-') as temporary:
                workspace = Path(temporary).resolve()
                files, instruction = fixtures.CASES[case]
                for name, content in files.items():
                    target = workspace / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(content, encoding='utf-8')
                prompt = SCOPE + instruction
                deadline = started + args.timeout
                for attempt in range(args.attempts):
                    if time.monotonic() >= deadline:
                        break
                    try:
                        result = learning_agents.execute(profile, workspace, prompt, deadline, args.max_turns)
                    except (OSError, ValueError, TimeoutError) as exc:
                        result = {'success': False, 'error': str(exc), 'messages': [], 'stop_reason': 'error'}
                    try:
                        passed, coverage, failure = fixtures.grade(case, workspace)
                    except Exception as exc:
                        passed, coverage, failure = False, 'grader failed', type(exc).__name__ + ': ' + str(exc)
                    # Passing files after a timed-out or errored execution still count as failure.
                    accepted = bool(passed and result.get('success') and time.monotonic() <= deadline)
                    record['attempts'].append({'number': attempt + 1, 'execution': result,
                                               'passed': accepted, 'coverage': coverage, 'failure': failure})
                    if accepted:
                        record['passed'] = True
                        break
                    prompt = SCOPE + instruction + '\nIndependent checks did not pass. Re-read the files and repair the solution.'
                # Only bounded regular files; never follow generated links into user data.
                artifacts = {}
                total = 0
                for file in sorted(workspace.rglob('*')):
                    if file.is_symlink() or not file.is_file() or not file.resolve().is_relative_to(workspace):
                        continue
                    if '__pycache__' in file.parts or '.git' in file.parts:
                        continue
                    if file.stat().st_size > 65536 or total + file.stat().st_size > 262144:
                        continue
                    total += file.stat().st_size
                    artifacts[file.relative_to(workspace).as_posix()] = file.read_text(encoding='utf-8', errors='replace')
                record['artifacts'] = artifacts
            record['elapsed_seconds'] = round(time.monotonic() - started, 3)
            path = directory / 'run.json'
            save(path, sanitize(record, (secret,)))
            paths.append(str(path))
    return {'runs': paths, 'notice': 'Synthetic public pilot; no model was trained.'}


def review(args):
    record = load(args.run)
    if not (args.approve and args.shareable and record.get('passed') and args.reviewer.strip() and args.note.strip()):
        raise ValueError('Review requires a passing run, --approve --shareable, named reviewer and review note')
    path = Path(args.run).with_name('review.json')
    receipt = {'run_hash': digest(record), 'approved': True, 'shareable': True,
               'reviewer': args.reviewer, 'note': args.note, 'reviewed_at': time.time()}
    save(path, receipt)
    return {'review': str(path), 'notice': 'Local review attestation, not authenticated independent certification.'}


def export(args):
    rows, sources, seen = [], [], set()
    for path in args.runs:
        record = load(path)
        receipt = load(Path(path).with_name('review.json'))
        if record.get('split') != 'train' or not record.get('passed'):
            raise ValueError('Only passing training-split runs may be exported')
        if receipt.get('run_hash') != digest(record) or not receipt.get('approved') or not receipt.get('shareable'):
            raise ValueError('Missing or stale exact-run shareability approval')
        if record['id'] in seen:
            raise ValueError('Duplicate run')
        seen.add(record['id'])
        successful = record['attempts'][-1]
        execution = successful['execution']
        messages = execution.get('messages')
        if not successful.get('passed') or not execution.get('exportable') or not messages:
            raise ValueError('Driver did not provide a portable training conversation; opaque CLI logs cannot be exported')
        # Tool schemas are required alongside tool calls for trainer compatibility.
        row = {'messages': messages}
        if execution.get('tools'):
            row['tools'] = execution['tools']
        rows.append(row)
        sources.append({'id': record['id'], 'run_hash': digest(record), 'profile': record['profile'],
                        'protocol_hash': record['protocol_hash'], 'reviewer': receipt['reviewer']})
    output = Path(args.output).expanduser()
    manifest = output.with_suffix(output.suffix + '.manifest.json')
    if output.exists() or manifest.exists():
        raise ValueError('Dataset or provenance manifest already exists')
    body = ''.join(json.dumps(row) + '\n' for row in rows)
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd = os.open(output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        stream.write(body)
    save(manifest, {'sources': sources, 'dataset_sha256': hashlib.sha256(body.encode()).hexdigest(),
                    'notice': 'Public pilot tasks are not unseen evaluation data. Review trainer format before training.'})
    return {'dataset': str(output), 'manifest': str(manifest), 'examples': len(rows)}


def compare(args):
    groups = [[load(path) for path in paths] for paths in (args.baseline, args.candidate)]
    maps = []
    for group in groups:
        mapping = {(r['case'], r['repetition']): r for r in group}
        if len(mapping) != len(group):
            raise ValueError('Duplicate case/repetition in comparison')
        if len({digest(r['profile']) for r in group}) != 1:
            raise ValueError('Each comparison side must use one exact deployment profile')
        maps.append(mapping)
    if maps[0].keys() != maps[1].keys():
        raise ValueError('Comparison requires matching cases and repetitions; include failed runs')
    records = groups[0] + groups[1]
    for driver in ('codex', 'claude'):
        versions = {attempt['execution'].get('version', 'unknown') for r in records
                    if r['profile']['driver'] == driver for attempt in r['attempts']}
        if len(versions) > 1 or 'unknown' in versions:
            raise ValueError('Comparison requires a recorded, matching installed CLI version for ' + driver)
    if len({r['protocol_hash'] for r in records}) != 1 or any(digest(r['protocol']) != r['protocol_hash'] for r in records):
        raise ValueError('Comparison requires identical suite, context and execution budgets')
    if any(r['protocol']['context_label'] == 'active-user-configuration-unfrozen' for r in records):
        raise ValueError('Record a reviewed --context-label for reproducible comparisons')
    if len({r['split'] for r in records}) != 1 or records[0]['split'] == 'train':
        raise ValueError('Compare on the same validation or holdout split')
    rows = []
    for label, group in zip(('baseline', 'candidate'), groups):
        successes = sum(r.get('passed') is True for r in group)
        rows.append({'role': label, 'model': group[0]['profile'], 'score': round(100 * successes / len(group), 2),
                     'passed': successes, 'total': len(group),
                     'mean_seconds': round(sum(r['elapsed_seconds'] for r in group) / len(group), 3)})
    regressions = [f'{case}:{rep}' for (case, rep), before in maps[0].items()
                   if before.get('passed') and not maps[1][case, rep].get('passed')]
    return {'ranking': sorted(rows, key=lambda row: -row['score']), 'regressions': regressions,
            'automatic_promotion': False,
            'notice': 'Public six-case pilot only. Split labels do not create unseen tasks; use fresh private evaluations before promotion.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', action='version', version='ai-learn ' + VERSION)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('run')
    p.add_argument('--profile', required=True)
    p.add_argument('--case', choices=['all', *fixtures.CASES], default='all')
    p.add_argument('--split', choices=['train', 'validation', 'holdout'], default='validation')
    p.add_argument('--attempts', type=int, default=3)
    p.add_argument('--timeout', type=float, default=120)
    p.add_argument('--max-turns', type=int, default=8)
    p.add_argument('--repetitions', type=int, default=1)
    p.add_argument('--context-label', default='active-user-configuration-unfrozen')
    p.add_argument('--state-dir', default=str(Path.home() / '.local/state/ai-setup/learning'))
    p.add_argument('--allow-execution', action='store_true')
    p.set_defaults(action=run)
    p = commands.add_parser('review')
    p.add_argument('run'); p.add_argument('--reviewer', required=True); p.add_argument('--note', required=True)
    p.add_argument('--approve', action='store_true'); p.add_argument('--shareable', action='store_true')
    p.set_defaults(action=review)
    p = commands.add_parser('export')
    p.add_argument('runs', nargs='+'); p.add_argument('--output', required=True); p.set_defaults(action=export)
    p = commands.add_parser('compare')
    p.add_argument('--baseline', nargs='+', required=True); p.add_argument('--candidate', nargs='+', required=True)
    p.set_defaults(action=compare)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(args.action(args), indent=2))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.exit(2, 'ai-learn: ' + str(exc) + '\n')


if __name__ == '__main__':
    main()
