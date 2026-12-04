#!/usr/bin/env bash
# Discovery only; every proposed factor must be verified against its source.
set -eu
w=.v22-local/p19-screen
p=Research/P19I00006/Small/Work/pari
export LD_LIBRARY_PATH="$p/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
for d in "$@"; do
    status=0
    timeout 55 "$p/usr/bin/ecm" -q -c 44 100000 < "$w/phi$d.ecm" > "$w/phi$d.ecm.result" || status=$?
    printf 'phi%s status=%s\n' "$d" "$status"
done
