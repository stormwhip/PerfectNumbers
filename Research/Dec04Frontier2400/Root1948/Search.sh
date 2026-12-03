#!/usr/bin/env bash
# Bounded discovery; only Replay.py accepts outputs.
set -u
d=Research/Dec04Frontier2400/Root1948/Work
for f in "$@"; do
  s="$d/F$f"
  out="$s${RUN_SUFFIX:-}"
  allow="$d/axis.allow"
  if [[ -f $s.allow ]]; then allow="$s.allow"; fi
  args=(--factor-cache "$d/base.hints" --prime-candidates "$allow")
  if [[ -f $s.hints ]]; then args=(--factor-cache "$s.hints" "${args[@]:2}"); fi
  timeout "${WALL:-14}" .v22-local/ProofTreeV22 "$s.seed" "$out.v22" "${args[@]}" --adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 32 --knapsack 3000 --cyclo-quota --lte-reserve-affine --lte-reserve-return --trial 75000 --nodes "${NODES:-4500}" --depth "${DEPTH:-90}" --seconds "${SEARCH_SECONDS:-11}" > "$out.log" 2>&1
  printf 'f=%s status=%s\n' "$f" "$?"
done
exit 0
