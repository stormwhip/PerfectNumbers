#!/usr/bin/env bash
set -eu
work=Research/P19I00009/A/Work
low=${LOW:-/mnt/e/PerfectNumbers/.agents/worktrees/research-dec04-2400/Research/Dec04Frontier2400/LowKeys/Work}
export LD_LIBRARY_PATH="$low/ecm/usr/lib/x86_64-linux-gnu"
if [[ ${1:-} == deep ]]; then
    for n in 37 43 49; do
        base="$work/Phi137-$n"
        awk '{print $NF}' "$base.ecm" > "$base.deep.input"
        timeout 45s "$low/ecm/usr/bin/ecm" -q -c "${CURVES:-100}" "${B1:-50000}" < "$base.deep.input" > "$base.deep.ecm" || true
    done
    exit 0
fi
for f in "$work"/Phi137-??.input; do
    # GMP-ECM exit code is a bit mask; nonzero commonly means a factor was found.
    "$low/ecm/usr/bin/ecm" -q -c "${CURVES:-32}" "${B1:-11000}" < "$f" > "${f%.input}.ecm" || true
done
