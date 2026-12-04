#!/usr/bin/env bash
# Optional discovery: resume portions of the three live anchor-22 x16 children.
set -eu
w=Research/P19I00009/A/Work
e=${RESUME:-/mnt/e/PerfectNumbers/.agents/worktrees/research-p19-i00009/.agents/worktrees/p19-e-engine/Research/P19I00009/E/Resume.py}
for j in 4 6 10; do
    (
        k=KGe22x16D$j
        r="$w/ResumeRegistry-$k.json"
        o="$w/resume-$k"
        python3 -I -S -B "$e" --seed "$w/$k.seed" --workspace "$o" --registry "$r" --import-tree "$w/$k.splitplus.v22"
        python3 -I -S -B "$e" --seed "$w/$k.seed" --workspace "$o" --registry "$r" --engine "$w/ProofTreeV22" \
          --hints "$w/$k.hints" --candidates "$w/$k.allow" --profile paired --resume-leaves 5 --nodes 4500 \
          --seconds 4 --depth 250 --resume-order headroom --resume-seconds 45
    ) > "$w/$j.resume22.log" 2>&1 &
done
wait
