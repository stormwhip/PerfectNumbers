#!/usr/bin/env bash
# Run from repository root. Producer output is untrusted until cold replay.
set -eu
work=Research/P19I00009/A/Work
engine=${ENGINE:-$PWD/$work/ProofTreeV22}
[[ -x $engine ]] || { printf 'Missing producer: %s\n' "$engine" >&2; exit 1; }
run() {
    local file="$1" opt=() key
    key=${file%.seed}
    [[ ! -s $key.hints ]] || opt+=(--factor-cache "$key.hints")
    [[ ! -s $key.allow ]] || opt+=(--prime-candidates "$key.allow")
    local code=0
    "$engine" "$file" "$key.${TAG:-stock}.v22" "${opt[@]}" \
      --adaptive --propagate --blocks --cyclo-supply --joint-cyclo \
      --lte-supply --price --supply --forest 32 --knapsack 3000 \
      --cyclo-quota --lte-reserve-affine --lte-reserve-return \
      --trial "${TRIAL:-75000}" --nodes "${NODES:-8500}" --depth 180 --seconds "${SECONDS_LIMIT:-9}" \
      > "$key.${TAG:-stock}.log" 2>&1 || code=$?
    printf '%s status=%d open=%s\n' "${key##*/}" "$code" "$(grep -cx open "$key.${TAG:-stock}.v22" || true)"
    return 0
}
export engine TAG TRIAL NODES SECONDS_LIMIT
export -f run
shopt -s nullglob
for scope in "$@"; do
    if [[ $scope == KGe* ]]; then
        if [[ $scope == *=root ]]; then
            matches=("$work"/"${scope%=root}".seed)
        elif [[ $scope == *D* ]]; then
            matches=("$work"/"$scope".seed)
        else
            matches=("$work"/"$scope"D*.seed)
        fi
    else
        matches=("$work"/KGe"$scope"x*.seed)
        filtered=()
        for f in "${matches[@]}"; do
            [[ ${f##*/} != *D* ]] && filtered+=("$f")
        done
        matches=("${filtered[@]}")
    fi
    ((${#matches[@]})) || continue
    printf '%s\0' "${matches[@]}" | xargs -0 -n1 -P "${PARALLEL:-3}" bash -c 'run "$1"' _
done
