#!/usr/bin/env bash
# Discovery only; no conclusions from non-finding. Stage-specific stable files.
set -eu
base=Research/P19I00009/A
work=$base/Work
low=${LOW:-/mnt/e/PerfectNumbers/.agents/worktrees/research-dec04-2400/Research/Dec04Frontier2400/LowKeys/Work}
export LD_LIBRARY_PATH="$low/ecm/usr/lib/x86_64-linux-gnu"
for name in H16-17 H18-19 S6-7; do
    (
       timeout 125s "$low/ecm/usr/bin/ecm" -q -c 120 340000 < "$work/$name.input" > "$work/$name.tail3.ecm" || true
    ) &
done
wait
