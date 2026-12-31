#!/usr/bin/env bash
set -euo pipefail

trap 'exit 130' INT
trap 'exit 143' TERM

setup_error() {
    local status=${2:-1}
    printf 'Setup failed: %s\n' "$1" >&2
    exit "$status"
}

if (( $# != 0 )); then
    setup_error 'check.sh accepts no arguments'
fi

root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P) || setup_error 'cannot resolve repository root'
cd -- "$root" || setup_error 'cannot enter repository root'

printf '==> Setup\n'
command -v uv >/dev/null || setup_error 'uv 0.14.0 is required on PATH'
uv_version=$(uv --version) || setup_error 'cannot determine uv version' "$?"
if [[ $uv_version != 'uv 0.14.0' && $uv_version != 'uv 0.14.0 '* ]]; then
    setup_error "expected uv 0.14.0, found $uv_version"
fi
printf '%s\n' "$uv_version"

[[ -f uv.lock ]] || setup_error 'uv.lock is missing'
[[ -r .python-version ]] || setup_error '.python-version is missing or unreadable'
python_version=$(<.python-version)
[[ $python_version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || setup_error '.python-version must pin an exact Python version'

if [[ -n ${UV_PROJECT_ENVIRONMENT:-} && $UV_PROJECT_ENVIRONMENT != .venv && $UV_PROJECT_ENVIRONMENT != "$root/.venv" ]]; then
    setup_error 'UV_PROJECT_ENVIRONMENT must select the repository .venv'
fi
if [[ -n ${UV_PROJECT:-} && $UV_PROJECT != . && $UV_PROJECT != "$root" ]]; then
    setup_error 'UV_PROJECT must select the repository root'
fi
case ${UV_FROZEN:-} in
    ''|0|false) ;;
    *) setup_error 'UV_FROZEN conflicts with lock verification' ;;
esac
case ${UV_NO_MANAGED_PYTHON:-} in
    ''|0|false) ;;
    *) setup_error 'UV_NO_MANAGED_PYTHON conflicts with the managed Python pin' ;;
esac

export UV_PROJECT="$root" UV_PROJECT_ENVIRONMENT="$root/.venv"
unset VIRTUAL_ENV CONDA_PREFIX UV_ACTIVE

find_managed_python=(uv python find --managed-python --system "$python_version")
python_path=$("${find_managed_python[@]}") || {
    status=$?
    case $status in
        130|143) exit "$status" ;;
    esac
    uv python install "$python_version" || setup_error "cannot install managed Python $python_version" "$?"
    python_path=$("${find_managed_python[@]}") || setup_error 'cannot locate managed Python' "$?"
}
if [[ -n ${UV_PYTHON:-} && $UV_PYTHON != "$python_version" && $UV_PYTHON != "$python_path" ]]; then
    setup_error 'UV_PYTHON conflicts with .python-version'
fi
resolved_version=$("$python_path" -c 'import platform; print(platform.python_version())') || setup_error 'cannot read managed Python version' "$?"
[[ $resolved_version == "$python_version" ]] || setup_error "expected Python $python_version, found $resolved_version"

uv sync --locked --group dev --python "$python_path" --managed-python || setup_error 'locked dependency sync failed' "$?"
project_run=(uv run --no-sync --python "$python_path" --managed-python)
"${project_run[@]}" python -c '
import platform
import sys
from importlib.metadata import version

resolved = platform.python_version()
if resolved != sys.argv[1]:
    raise SystemExit(f"Expected project Python {sys.argv[1]}, found {resolved}")
print(f"Python {resolved}")
for name in ("ruff", "basedpyright"):
    print(f"{name} {version(name)}")
' "$python_version" || setup_error 'cannot verify project Python and tool versions' "$?"
printf 'Setup: passed (exit 0)\n'

failed_phases=0

run_phase() {
    local label=$1 status
    shift
    printf '\n==> %s\n' "$label"
    if "${project_run[@]}" "$@"; then
        printf '%s: passed (exit 0)\n' "$label"
    else
        status=$?
        printf '%s: failed (exit %s)\n' "$label" "$status" >&2
        case $status in
            130|143) exit "$status" ;;
        esac
        failed_phases=$((failed_phases + 1))
    fi
}

run_phase 'Lint' ruff check src tests scripts examples
run_phase 'Formatting' ruff format --check src tests scripts examples
run_phase 'Types' basedpyright
run_phase 'Tests' python scripts/run_tests.py

printf '\nSummary: %s passed, %s failed\n' "$((4 - failed_phases))" "$failed_phases"
if (( failed_phases != 0 )); then
    exit 1
fi
