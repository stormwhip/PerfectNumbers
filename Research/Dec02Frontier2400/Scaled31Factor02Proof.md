# `(31,268)`: strict Euler prime cutoff `q<2·10^581`

The [three-unit bound](Scaled31Factor03Proof.md) drops to **`2·10^581`**, with 27 complete census windows independently replayed to the identical [compact digest](Scaled31Factor02Digest.json). The analytic quotient rows `(269,11,1)`, `(269,13,2)`, `(269,17,1)` have respectively 110,377, 911 and 2 actual multipliers; the strict decimal floors are at least 2412, 2413 and 2418. The digests bind every computed quotient, lift depth and comparison; the verifier recomputes them rather than taking the digests as an assumption.

The [double-cache CRT join](FastJoinDouble31.cpp) precomputes the residue of each side for two coprime extra filters. The unique reconstruction either wraps once modulo the common CRT modulus or does not, and the precomputed pair is tested for the same wrap on both filters. It only discards pairs violating a necessary modular residue. Every surviving pair still goes through the complete extra filters and exact divisibility check. The original bucket join and this join gave equal structured answers on 1,800 small randomized cases, in addition to the two complete runs.

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoinDouble31.cpp -o /tmp/PNFastJoinDouble31
python -I -S -B VerifyScaled31.py 2 /tmp/PNKernelRough /tmp/PNScale02.json --exponent 581 --fast-join /tmp/PNFastJoinDouble31 --workers 3 --summarize
cmp /tmp/PNScale02.json Scaled31Factor02Digest.json
```

This tighter bound is not a new complete coordinate, key or shard; nested scopes are counted in their own ledgers.
