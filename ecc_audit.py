"""Read-only AgentShield adapter; intentionally no arbitrary upstream flags."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--path', type=Path, help='Explicit authorized configuration directory')
    parser.add_argument('--format', choices=('terminal', 'json', 'markdown'), default='terminal')
    parser.add_argument('--output', type=Path, help='Create a private report file; never overwrite')
    parser.add_argument('--version', action='store_true')
    args = parser.parse_args(argv)
    if not args.version and (args.path is None or not args.path.expanduser().is_dir()):
        parser.error('--path must name an existing authorized directory')
    if args.output and args.output.exists():
        parser.error('Report already exists; choose a new --output path')
    try:
        runtime = json.loads(Path(__file__).with_name('runtime.json').read_text(encoding='utf-8'))
        command = [runtime['node'], runtime['entry']]
        if args.version:
            command.append('--version')
        else:
            command.extend(['scan', '--path', str(args.path.expanduser().resolve()), '--format', args.format])
        env = dict(os.environ, NO_COLOR='1', AGENTSHIELD_NO_CTA='1')
        # User Node preload flags could execute unrelated code before a static scan.
        env.pop('NODE_OPTIONS', None)
        if args.version:
            result = subprocess.run(command, env=env, capture_output=True, timeout=120)
            content = result.stdout
        else:
            # AgentShield exits immediately on critical findings; pipe writes can
            # truncate large JSON. Its file-output path uses synchronous writes.
            with tempfile.TemporaryDirectory(prefix='ai-config-audit-') as tmp:
                output = Path(tmp) / 'report'
                result = subprocess.run([*command, '--output', str(output)], env=env,
                                        capture_output=True, timeout=120)
                if result.returncode not in (0, 2):
                    sys.stderr.buffer.write(result.stderr)
                    return result.returncode
                content = output.read_bytes()
                if args.format == 'json':
                    report = json.loads(content)
                    if (not isinstance(report, dict) or not isinstance(report.get('findings'), list)
                            or not isinstance(report.get('summary'), dict)):
                        raise ValueError('Provider returned an invalid JSON audit report')
        if args.output:
            fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as report:
                report.write(content)
        else:
            sys.stdout.buffer.write(content)
        sys.stderr.buffer.write(result.stderr)
        return result.returncode
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as exc:
        print(f'AI configuration audit failed: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
