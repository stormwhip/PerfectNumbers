# `(31,268)`: strict cutoff `q<13·10^580`

The [two-unit cutoff](Scaled31Factor02Proof.md) improves to **`13·10^580`**. All 27 integer windows agree in the original and independently optimized complete replays; see the [stable receipt](Scaled31Factor013Digest.json). The largest CRT window has 4,501,313,101,843 primary interval pairs with zero full-filter survivors. The analytic rows `(269,11,1)`, `(269,13,2)`, `(269,17,1)` respectively exclude 472,861, 3,560 and 3 eligible quotient values, at decimal floors at least 2411, 2413 and 2417.

For repeated Hensel work, cache the map from the constant-term residue to its full set of mod-`p` roots and the derivative inverse for each residue. Later exact lifts use the same recurrence as before; at singular roots they enumerate every admissible child. Both code paths agree on 440 deterministic randomized root sets and on the complete analytic payload digests. No coverage is based on those regression samples alone.

```sh
cd Research/Dec02Frontier2400
c++ -O3 -std=c++17 KernelRough.cpp -lgmp -o /tmp/PNKernelRough
c++ -O3 -std=c++17 FastJoinDouble31.cpp -o /tmp/PNFastJoinDouble31
python -I -S -B VerifyScaled31.py 13 /tmp/PNKernelRough /tmp/PNScale013.json --exponent 580 --fast-join /tmp/PNFastJoinDouble31 --workers 3 --summarize
cmp /tmp/PNScale013.json Scaled31Factor013Digest.json
```

The next cutoff `12·10^580` introduces two more census windows, including a substantially wider `(269,25,1)` case. That cutoff is not claimed. The new bound is a statement inside the given key, not a whole key or a further line-grid count.
