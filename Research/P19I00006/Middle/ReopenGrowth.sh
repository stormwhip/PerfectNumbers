#!/usr/bin/env bash
set -eu
export PYTHONPATH="$PWD/Research/P19I00006/Small/Work/pari/usr/lib/python3/dist-packages"
bash Research/P19I00006/Small/Grow.sh "$1" --head "${2:-160}" --revisit
