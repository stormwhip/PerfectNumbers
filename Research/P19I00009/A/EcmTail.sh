#!/usr/bin/env bash
set -eu
work=Research/P19I00009/A/Work
low=${LOW:-/mnt/e/PerfectNumbers/.agents/worktrees/research-dec04-2400/Research/Dec04Frontier2400/LowKeys/Work}
export LD_LIBRARY_PATH="$low/ecm/usr/lib/x86_64-linux-gnu"
for inpath in "$@"; do
    for j in 1 2; do
        timeout "${WALL:-120}s" "$low/ecm/usr/bin/ecm" -q -c "${CURVES:-200}" "${B1:-250000}" < "$work/$inpath.input" > "$work/$inpath.tail$j.ecm" &
    done
done
wait || true
