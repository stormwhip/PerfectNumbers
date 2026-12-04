#!/usr/bin/env bash
set -eu
p=Research/P19I00006/Small/Work/pari
export PYTHONPATH="$PWD/$p/usr/lib/python3/dist-packages${PYTHONPATH:+:$PYTHONPATH}"
python3 -B -X int_max_str_digits=0 Research/P19I00006/T1Only3/Explore.py --gp "$p/usr/bin/gp" "$@"
