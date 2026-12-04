#!/bin/sh
# Discovery only: paired ordered BASE experiment; no proof claim from exit status.
set -eu
work="$HOME/closure-v23"
mkdir -p "$work/B"
for p in 67 71 61 59 53 47 43 41 37 29 23 17 5; do
  seed="$work/B/$p.seed"
  tree="$work/B/$p.tree"
  {
    printf '%s\n' V22SEED1 'bound 2400' 'exact 3 12' 'exact 398581 108' 'exact 797161 1' 'ban 7' 'ban 11' 'ban 13' 'ban 19' 'ban 31'
    for b in 5 17 23 29 37 41 43 47 53 59 61 67 71; do
      [ "$b" -lt "$p" ] || break
      echo "ban $b"
    done
    echo "present $p"
  } > "$seed"
  code=0
  "$work/V22" "$seed" "$tree" --nodes 30000 --seconds 5 --depth 22 --trial 20000 --road 4000 --blocks --price --forest 24 --knapsack 4000 --supply --reduced-three --propagate > "$work/B/$p.search.log" 2>&1 || code=$?
  [ "$code" -eq 0 ] || [ "$code" -eq 3 ] || { printf 'engine failure: %s\n' "$code"; exit "$code"; }
  printf 'B/%s: ' "$p"
  python3 -I -S -B Research/ProofTreeV22/Verify.py "$seed" "$tree"
done
