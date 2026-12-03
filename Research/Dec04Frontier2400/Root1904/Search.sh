#!/usr/bin/env bash
# Discovery only. Different runs use different SUFFIX values.
set -u
d=Research/Dec04Frontier2400/Root1904/Work
q="$1"; shift
for f in "$@"; do
  s="$d/Q${q}F${f}"
  args=()
  if [[ -f $s.hints ]]; then args+=(--factor-cache "$s.hints"); fi
  if [[ -f $s.allow ]]; then args+=(--prime-candidates "$s.allow"); fi
  out="$s${SUFFIX:-}"
  timeout "${WALL:-8}" .v22-local/ProofTreeV22 "$s.seed" "$out.v22" "${args[@]}" --adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 32 --knapsack 3000 --cyclo-quota --lte-reserve-affine --lte-reserve-return --trial 75000 --nodes "${NODES:-4000}" --depth "${DEPTH:-90}" --seconds "${SECONDS_LIMIT:-6}" > "$out.log" 2>&1
  printf 'q=%s f=%s status=%s\n' "$q" "$f" "$?"
done
