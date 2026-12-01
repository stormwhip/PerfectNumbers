# `(31,268)`: strict cutoff `q<3·10^581`

The [five-unit cutoff](Scaled31Factor05Proof.md) strengthens to `3·10^581`: 27 complete windows passed twice. In the first two analytic rows, the cyclotomic quotients are limited to 28,299 and 247 possibilities; the individual strict floors are at least 2412 and 2414. In `(269,17,1)`, the upper multiplier is now 8, still too small for `29` or any allowed prime `1 mod 58`. The only actual multiplier is 1, and the strict floor remains 2419.

The [bucketed CRT join](FastJoinBuckets31.cpp) exhausts 616,382,426,674 primary pairs in the largest row with zero secondary survivors. Its exact division and count interfaces are unchanged. Other rows use the original integer reserve and exact CRT/divisibility checks.

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoinBuckets31.cpp -o /tmp/PNFastJoinBuckets31
python -I -S -B VerifyScaled31.py 3 /tmp/PNKernelRough /tmp/PNScale03.json --exponent 581 --fast-join /tmp/PNFastJoinBuckets31 --workers 3
```

This improves the conditional Euler prime bound and does not change the count of keys or shards. The newly short linear windows already occur in the previously verified wide-coordinate receipts.
