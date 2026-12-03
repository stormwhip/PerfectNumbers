#!/usr/bin/env bash
# Discovery only, run at the repository root.
set -u
d=Research/Dec04Frontier2400/Root1916/Work
q=$1
shift
for h in "$@"; do
  s="$d/Q${q}f$h"
  out="$s${RUN_SUFFIX:-}"
  args=()
  allow="$s.allow"
  if [[ -n ${MAX_BIG_DIGITS:-} && -f $allow ]]; then
    allow="$out.allow"
    awk -v n="$MAX_BIG_DIGITS" 'length($0) <= n' "$s.allow" > "$allow"
  fi
  if [[ -f $allow ]]; then args+=(--prime-candidates "$allow"); fi
  if [[ -f $s.hints ]]; then args+=(--factor-cache "$s.hints"); fi
  timeout 24 .v22-local/ProofTreeV22 "$s.seed" "$out.v22" "${args[@]}" --adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 32 --knapsack 3000 --lte-reserve-affine --lte-reserve-return --joint-lte --cyclo-quota --trial 75000 --nodes "${NODES:-4000}" --depth "${DEPTH:-80}" --seconds 20 > "$out.log" 2>&1
  printf 'q=%s h=%s status=%s\n' "$q" "$h" "$?"
done
