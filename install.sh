#!/usr/bin/env bash
set -euo pipefail

setup_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# The shared skills manifest includes Unslop, Logo Design and PixelFX's Node runtime.
# Help must never enter the default installation/bootstrap path.
for setup_arg in "$@"; do
  case "$setup_arg" in
    -h|--help) exec python3 "$setup_root/setup.py" "$@" ;;
  esac
done
setup_home="$HOME"
setup_action=install
setup_only=all
setup_previous=
for setup_arg in "$@"; do
  if [[ "$setup_previous" == --home ]]; then setup_home="$setup_arg"; fi
  if [[ "$setup_previous" == --only ]]; then setup_only="$setup_arg"; fi
  case "$setup_arg" in
    plan|verify|install|sync|update) setup_action="$setup_arg" ;;
    --home=*) setup_home="${setup_arg#--home=}" ;;
    --only=*) setup_only="${setup_arg#--only=}" ;;
  esac
  setup_previous="$setup_arg"
done

if [[ "$setup_action" == plan ]]; then
  exec python3 "$setup_root/setup.py" "$@"
fi

setup_python=python3
if [[ "$setup_action" == install || "$setup_action" == sync ]]; then
  # `all` installs defaults; add optional tools with --only all,strix,skillui.
  # `--only all,obscura` adds pinned web extraction; `--only obscura` installs it alone.
  # `--only voice` installs pinned Handy + an offline multilingual model on a desktop.
  # Speech-to-task guidance also ships with custom/rules; headless servers need no audio app.
  # `custom` installs planning/debugging/design/review/release skills and scoped client routing.
  # Obscura runs on demand with a global skill; Chromium remains the UI-test browser.
  # `quality` installs shared evaluation/testing CLIs without starting scans or servers.
  # `ecc` adds static AI-config audits and reviewed learning/retrieval skills; no capture hooks.
  # `learning` adds ai-learn: explicit agent practice, review/export and matched comparisons.
  # ai-collaborate: Claude leads design through prose-only plans/reviews; Codex implements locally.
  # `agentreach` installs global research skills/CLIs; social accounts stay opt-in.
  # `openrig` installs the shared specialist-team runtime; agents start on demand.
  # Ponytail skills and the on-demand Graphify CLI are part of the default profile.
  # Logo Design and all six Anti Slop skills use the shared pinned manifest.
  # Context Mode MCP (contextmode) is included too.
  # Context Mode uses native Node/SQLite; no capture/routing hooks are enabled.
  # Entire is in the default profile but repository capture remains opt-in.
  # Agent Wiki joins the default profile when its individual API key is configured.
  # Remote Hindsight: set HINDSIGHT_MCP_URL and --only hindsight,docs,hub.
  # Codex credentials can use ~/.config/ai-setup/secrets.env; see the integration guides.
  # Validate against setup.py's canonical component list before package changes
  # whenever a compatible Python is already available.
  setup_validated=false
  setup_prerequisites="${setup_only//[[:space:]]/}"
  setup_plan_args=(plan --home "$setup_home" --only "$setup_only")
  if [[ "$setup_action" == sync ]]; then setup_plan_args+=(--sync); fi
  setup_resolve_components() {
    local setup_plan
    setup_plan="$("$setup_python" "$setup_root/setup.py" "${setup_plan_args[@]}")"
    setup_prerequisites="$(sed -n 's/^Components: //p' <<< "$setup_plan" | tr -d '[:space:]')"
    [[ -n "$setup_prerequisites" ]] || { echo 'Installer plan returned no components.' >&2; return 1; }
    setup_validated=true
  }
  if command -v python3 >/dev/null && python3 -c 'import tomllib' >/dev/null 2>&1; then
    setup_resolve_components
  fi
  setup_heavy=false
  case ",$setup_prerequisites," in
    *,all,*|*,runtime,*|*,blog,*|*,gstack,*|*,integrations,*|*,hermes,*) setup_heavy=true ;;
  esac
  if [[ "$setup_heavy" == true && ! -f "$setup_home/.local/state/ai-setup/state.json" ]]; then
    setup_disk_path="$setup_home"
    [[ -d "$setup_disk_path" ]] || setup_disk_path="$(dirname "$setup_disk_path")"
    setup_free_kb="$(df -Pk "$setup_disk_path" | awk 'NR==2 {print $4}')"
    if [[ "$setup_free_kb" -lt 12582912 ]]; then
      echo 'A fresh full setup needs at least 12 GiB free for packages, builds, and browser runtimes. Free space and rerun.' >&2
      exit 1
    fi
  fi
  if [[ "$(uname -s)" == Linux ]]; then
    if ! command -v apt-get >/dev/null; then
      echo 'Automatic Linux prerequisites support Ubuntu/Debian. See README for other systems.' >&2
      exit 1
    fi
    setup_sudo=()
    if [[ "$EUID" != 0 ]]; then setup_sudo=(sudo); fi
    "${setup_sudo[@]}" apt-get update
    "${setup_sudo[@]}" apt-get install -y --no-install-recommends git curl ca-certificates python3 python3-venv
    if [[ "$setup_validated" == false ]]; then setup_resolve_components; fi
    case ",$setup_prerequisites," in
      *,voice,*)
        # Upstream Handy desktop libraries and clipboard utilities; no FUSE daemon required.
        "${setup_sudo[@]}" apt-get install -y --no-install-recommends libgtk-layer-shell0 libopenblas0 xclip wl-clipboard
        ;;
    esac
    if [[ "$setup_heavy" == true ]]; then
      # Browser/blog libraries belong to the full runtime, not Context7 or CLI setup.
      "${setup_sudo[@]}" apt-get install -y --no-install-recommends \
        build-essential unzip xz-utils ffmpeg fonts-liberation fonts-noto-color-emoji \
        libnss3 libatk-bridge2.0-0 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 \
        libxfixes3 libxrandr2 libgbm1 libcups2 libpango-1.0-0 libcairo2
      # Ubuntu 24.04+ renamed libasound2; ask apt for the available provider.
      if apt-cache show libasound2t64 >/dev/null 2>&1; then
        "${setup_sudo[@]}" apt-get install -y libasound2t64
      else
        "${setup_sudo[@]}" apt-get install -y libasound2
      fi
    fi
  elif [[ "$(uname -s)" == Darwin ]]; then
    if ! command -v brew >/dev/null; then
      echo 'Install Homebrew from https://brew.sh, then rerun this command.' >&2
      exit 1
    fi
    setup_packages=(git python@3.12)
    if [[ "$setup_heavy" == true ]]; then setup_packages+=(ffmpeg); fi
    brew install "${setup_packages[@]}"
    setup_python="$(brew --prefix python@3.12)/bin/python3.12"
  else
    echo 'On native Windows run install.ps1 in PowerShell.' >&2
    exit 1
  fi
  "$setup_python" -c 'import sys; assert sys.version_info >= (3,11), "Python 3.11+ required (Debian 12+ / Ubuntu 24.04+)"'
  if [[ "$setup_validated" == false ]]; then
    setup_resolve_components
  fi
  setup_venv="$setup_home/.local/share/ai-setup/venv"
  if [[ ! -x "$setup_venv/bin/python" ]]; then "$setup_python" -m venv "$setup_venv"; fi
  "$setup_venv/bin/python" -m pip install --disable-pip-version-check -r "$setup_root/requirements.txt"
fi

if [[ "$setup_action" == update && ! -x "$setup_home/.local/share/ai-setup/venv/bin/python" ]]; then
  echo 'Updates require an existing ai_setup Python environment. Run install first.' >&2
  exit 1
fi

exec "$setup_home/.local/share/ai-setup/venv/bin/python" "$setup_root/setup.py" "$@"
