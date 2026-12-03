#!/usr/bin/env bash
set -u
d=Research/Dec04Frontier2400/Euler36165StockScout/Work
for f in "$@"; do
  s="$d/$f"
  out="$s${SUFFIX:-}"
  args=()
  if [[ -f $s.hints ]]; then args+=(--factor-cache "$s.hints"); fi
  if [[ -f $s.allow ]]; then args+=(--prime-candidates "$s.allow"); fi
  if [[ ${EXTRA:-0} == 1 ]]; then args+=(--cyclo-return --cyclo-rebate --lte-reserve-parity --joint-lte); fi
  timeout "${WALL:-12}" .v22-local/ProofTreeV22 "$s.seed" "$out.v22" "${args[@]}" --adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 32 --knapsack 3000 --cyclo-quota --lte-reserve-affine --lte-reserve-return --trial 75000 --nodes "${NODES:-8500}" --depth "${DEPTH:-110}" --seconds "${SECONDS_LIMIT:-9}" > "$out.log" 2>&1
  printf '%s status=%s\n' "$f" "$?"
done
exit 0
