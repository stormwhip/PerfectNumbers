# A disjoint continuation of `(7,24):66:2:4:18`

The [checker](Check.py) first replays the [e4 certificate](../Deep66E4/Split632591.json) and reconstructs the exact fourth exponent `18` on `632591`, under canonical root 7, `19 ∤ N` and budget `10^2400`. This was the best attained size floor (2393) among the five remaining e4 values. The e6 packets are untouched.

In this scope, the exact divisor output forces prime `2551`, and its regenerated exact domain is `{2,4,6,10,12,14,16,18,20,22,24}` with bare size tail 52. The [packet](Split2551.json) excludes **10 of 11** values: nine forest bounds (base-10 floors 2408–2613) and one minimum-valuation abundance guard. Specifically, at exact `v_2551=14`, distinct forced primes 3, 5, and 13 each have valuation at least 1; using these as lower bounds gives a strict abundance excess of at least 0.011047925. No extra valuation is assumed exact.

Only `v_2551=2` remains in this scope. A bounded witness-growth run reached floor 2336 for it; that is not an impossibility bound. Direct forced-small-prime minimum abundance there was approximately 1.69922, below contradiction. Tested alternative exact pivots (`2113`, `2357`, `2801`) would have 16, 17, and 15 live values respectively, so no further split was pursued in this bounded run. There is **no completed fourth exponent, third exponent, first fiber, key, or shard**.

The [receipt](Receipt.json) pins the inherited and local proofs. The [tests](Tests.py) cover the pinned residual and a corrupted abundance atom.

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66E4K18/Check.py
python -I -S -B Research/Dec04Frontier2400/Root724/Deep66E4K18/Tests.py -v
```
