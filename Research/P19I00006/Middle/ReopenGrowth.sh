#!/usr/bin/env bash
set -eu
export PYTHONPATH="$PWD/Research/P19I00006/Small/Work/pari/usr/lib/python3/dist-packages"
python3 -B -X int_max_str_digits=0 Research/P19I00006/Middle/ReopenGrowth.py "$1" --promote
bash Research/P19I00006/Small/Work/deepen.sh "$1" "${2:-160}"
