#!/usr/bin/env bash
set -u
d=Research/Dec04Frontier2400/Root1930/Work
for name in "$@"; do
    s="$d/$name"; out="$s${SUFFIX:-}"
    allow="$d/large.txt"; extra=()
    if [[ -f $s.allow ]]; then allow="$s.allow"; fi
    if [[ -f $s.hints ]]; then extra=(--factor-cache "$s.hints"); fi
    timeout "${WALL:-16}" .v22-local/ProofTreeV22 "$s.seed" "$out.v22" --prime-candidates "$allow" "${extra[@]}" --adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 32 --knapsack 3000 --cyclo-quota --lte-reserve-affine --lte-reserve-return --trial 75000 --nodes "${NODES:-5000}" --depth "${DEPTH:-90}" --seconds "${SECONDS_LIMIT:-12}" > "$out.log" 2>&1
    printf '%s status=%s\n' "$name" "$?"
done
exit 0
