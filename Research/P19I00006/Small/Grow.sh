#!/usr/bin/env bash
# Optional discovery launcher for Linux or WSL; no packages are installed.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
staged="$here/Work/pari/usr/lib/python3/dist-packages"
if [[ -d $staged ]]; then
    export PYTHONPATH="$staged${PYTHONPATH:+:$PYTHONPATH}"
fi
exec "${PYTHON:-python3}" -B -X int_max_str_digits=0 "$here/Grow.py" "$@"
