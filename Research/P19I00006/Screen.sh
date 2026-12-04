#!/usr/bin/env bash
# Discovery only. Run from the repository root; validate finished trees separately.
set -u
out=.v22-local/p19-screen
mkdir -p "$out"
q=109912203092239643840221
printf '%s\n' "$q" > "$out/allow"
if (( $# == 0 )); then
    set -- 1 2 4 5 6 8 9 10 12 13 16 17 18 20 22 24 25 26 28 30 33 36 37 38 40 42
fi
for f in "$@"; do
    printf 'V22SEED1\nbound 2400\nexact 19 18\nexact %s %s\n' "$q" "$f" > "$out/$f.seed"
    timeout 14 .v22-local/ProofTreeV22 "$out/$f.seed" "$out/$f.v22" \
        --prime-candidates "$out/allow" --adaptive --propagate --blocks \
        --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 24 \
        --trial 25000 --nodes 450 --depth 7 --seconds 8 > "$out/$f.log" 2>&1
    status=$?
    printf 't=%s search_status=%s\n' "$f" "$status"
done
