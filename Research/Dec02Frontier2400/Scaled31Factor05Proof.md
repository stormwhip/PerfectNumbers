# `(31,268)`: strict cutoff `q<5·10^581`

The [previous cutoff](Scaled31Factor08Proof.md) tightens to `5·10^581` via a full 27-window replay. Both cold executions agree on [every window](Scaled31Factor05Coverage.json). The two previous analytic rows have 5,146 and 56 allowed multipliers with strict floors at least 2413 and 2414. The new nonsquare `(269,17,1)` row has only `(h,d)=(28,29)` from the exact sigma and rough-block bounds. Its cyclotomic quotient `Φ29(r)/q` is at most 1; `q^5>10^2400` forces linear Euler. Exact Hensel exclusion caps the two fixed-row refunds by `31^27` and `3229^12`. Since `r^28>q/2`, the bound `XQ^3/(4·31^27·3229^12)` has strict decimal floor 2419.

The largest window now has **182,921,339,288** primary CRT pairs. To make the scan practical, the [indexed join](FastJoinBuckets31.cpp) stores each right-hand CRT contribution in the sorted bucket for its residue modulo the first extra filter. For each left-hand contribution and either wrap, the allowed first residues determine exactly which right-hand buckets to query by binary search. It counts the full primary interval separately, applies the remaining necessary congruences, and reports zero final survivors for this window. An independent comparison over 1,800 generated wrapped joins matched output multisets and exact counts.

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoinBuckets31.cpp -o /tmp/PNFastJoinBuckets31
python -I -S -B VerifyScaled31.py 5 /tmp/PNKernelRough /tmp/PNScale05.json --exponent 581 --fast-join /tmp/PNFastJoinBuckets31 --workers 3
```

This conditional cutoff does not close the key, shard, either axis, or origin. The smaller cutoff's additional short windows are all in previously counted wide coordinates.
