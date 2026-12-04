#!/usr/bin/env bash
# Discovery only. Each process writes a fresh variant, never the screen checkpoint.
set -u
out=.v22-local/p19-screen
nodes=${P19_NODES:-6500}
seconds=${P19_SECONDS:-15}
trial=${P19_TRIAL:-45000}
depth=${P19_DEPTH:-13}
for f in "$@"; do
    timeout $((seconds+12)) .v22-local/ProofTreeV22 "$out/$f.seed" "$out/$f.deep-$nodes.v22" \
        --prime-candidates "$out/$f.allow" --factor-cache "$out/$f.hints" \
        --adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply \
        --price --supply --forest 32 --trial "$trial" --knapsack 1700 \
        --nodes "$nodes" --depth "$depth" --seconds "$seconds" > "$out/$f.deep-$nodes.log" 2>&1
    status=$?
    printf 't=%s search_status=%s\n' "$f" "$status"
done
