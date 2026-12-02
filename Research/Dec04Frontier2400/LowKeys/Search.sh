#!/usr/bin/env bash
# Run from repository root. Discovery only; each finished output must be replayed.
set -u
d=Research/Dec04Frontier2400/LowKeys/Work
p=$1
shift
for h in "$@"; do
  base="$d/P${p}f$h"
  extra=()
  if [[ -f $base.allow ]]; then extra+=(--prime-candidates "$base.allow"); elif [[ $p = 19 ]]; then extra+=(--prime-candidates "$d/large.txt"); fi
  if [[ -f $base.hints ]]; then extra+=(--factor-cache "$base.hints"); fi
  if [[ -n ${LK_ENRICH:-} ]]; then extra+=(--knapsack 3000 --lte-reserve-affine --lte-reserve-return --joint-lte --cyclo-rebate --cyclo-quota --euler 250 --rough-blocks 500000); fi
  timeout 28 .v22-local/ProofTreeV22 "$base.seed" "$base.v22" "${extra[@]}" --adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 32 --trial "${LK_TRIAL:-75000}" --nodes "${LK_NODES:-600}" --depth "${LK_DEPTH:-8}" --seconds "${LK_SECONDS:-20}" > "$base.log" 2>&1
  printf 'p=%s h=%s status=%s\n' "$p" "$h" "$?"
done
