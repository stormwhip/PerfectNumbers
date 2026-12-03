# Complete first-fiber exclusion (7,24):72

[Cold replay](Check.py) completes the sole open branch of [the inherited f72:g4 packet](../Residual/Third72-4.json). Its fixed prefix is `7^24`, `31280679788951^72`, `1134853729106165863591^4`, and `2105593313^6`, under `19 ∤ N` and `N ≤ 10^2400` for an odd perfect number. The [Novel](../Novel/Split72.json) and [Residual](../Residual/Third72-6.json) siblings are independently rechecked and not recounted.

The [completion packet](Completion.json) splits on the certified forced prime 2551. The exact directly compatible domain is `{2,4,6,10,12,14,16,18,20,22,24}` and the strictly increasing bare size tail starts at 54. Eight exact branches have strict size forests, independently replayed with both integer recurrences; three (`2,14,20`) are closed by abundancy. At the limiting exponent `2`, exact divisor sums force the distinct primes `3,5,11`; none is already exact or banned. Only their **minimum** valuations `(1,1,1)` are used to prove `σ(N)/N > 2` (the exact lower bound exceeds 2 by at least 37,162,211 billionths). In particular, neither 251 nor 1471 is fixed as an exact component: their exploratory subtrees are unnecessary. At exponent 14 the minimum valuation of 5 is 2, and all others are recomputed from exact outputs as well.

This adds one complete first fiber, moving cumulative coverage from **19/43 to 20/43**, with 23 open. No whole-key or shard claim. The [pinned receipt](Receipt.json) is compared with the exact cold replay, and the default entry rejects incomplete coverage rather than printing success. Explicit partial mode is available only to Python callers (exercised by the omission test).

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Deep72/Check.py
python -I -S -B Research/Dec04Frontier2400/Root724/Deep72/Tests.py -v
```

A separate discovery-only `f=66:g=2` control split on `595311860829152636957` (ten directly compatible exponents, bare tail 27). Six had candidate strict forests; `{1,2,4,6}` remained open after bounded growth. No `f=66` coverage is certified here.

[Probe.py](Probe.py) is discovery-only; it is not imported by the checker. The [tests](Tests.py) exercise removal of a directly live branch, repeated or non-forced primes, and an abundancy witness with insufficient mass.
