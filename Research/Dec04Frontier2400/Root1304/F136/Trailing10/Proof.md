# Exact `v_Q=10` exclusion under `(13,4):136`

Here `Q=130499706228654658170271427`. The [checker](Check.py) replays the frozen [partial parent](../Receipt.json), reconstructs the exact child `13^4,30941^136,Q^10`, and verifies the **complete** factorization `σ(Q^10)=23·605023·355116037·P`. The first three factors are deterministic MR64 primes and `P` is a 246-digit prime with a 33-row ECPP chain in the [packet](Packet.json).

The exact `v_P` domain is `{1}`. The compulsory output already contains one copy; the bare size cutoff is at exponent 4, and exact arithmetic excludes every other exponent below it. Thus `P` is the unique Euler prime. The exact output then forces `3` and `5` from `(P+1)/2` and `23` from `σ(Q^10)`. Their ordinary exponents are at least two, not assumed exact. The product of their minimum abundancies and the original three fixed abundancies (even omitting that of `P`) exceeds two by more than **0.028462392**. No forest or additional split is required.

The [receipt](Receipt.json) closes only `v_Q=10`, leaving `{6,12}`. Neither was searched in this continuation. No first-fiber, key, or shard closure is claimed. The [tests](Tests.py) check the pinned residual and reject a weakened or nonforced abundance witness.

```sh
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Trailing10/Check.py
python -I -S -B Research/Dec04Frontier2400/Root1304/F136/Trailing10/Tests.py -v
```
