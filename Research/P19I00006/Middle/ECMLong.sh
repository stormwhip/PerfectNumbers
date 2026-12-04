#!/usr/bin/env bash
# Discovery only. Output and input are outside Git; retained factors undergo replay.
set -eu
w=.v22-local/p19-screen
p=Research/P19I00006/Small/Work/pari
export LD_LIBRARY_PATH="$p/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
s=$1
limit=$2
curves=$3
shift 3
for d in "$@"; do
    status=0
    timeout "$s" "$p/usr/bin/ecm" -q -c "$curves" "$limit" < "$w/phi$d.ecm" > "$w/phi$d.long-$limit.result" || status=$?
    printf 'phi%s status=%s\n' "$d" "$status"
done
