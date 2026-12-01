# `(31,268)` origin: exclude Euler exponent 9

The preceding [origin layer](Origin13Proof.md) leaves `α≤9`. Here `σ(q^9)` has length 10. At 3229 the only possible orders are 1 and 2, neither yielding supply in the origin. At 31, exclude order 2 by the origin condition and order 1 by `31∤10`, but keep order 5 and 10 with their actual lifted valuation. In the high tail we use the inherited loose Nielsen bound `31^i ≤ 31²·10·q` instead of capping the valuation by the length.

With the [1/8 reserve](Reserve8Proof.md) and the frozen [ordinary net premiums](../DualKeyBreakthrough2400/Literature/Report.md), first exclude an internal origin base using Euler exponent `7α/8` and the fact the rough blocks have no prime below `10^11+1`. Then charge the full exterior `q^α`. The `10^42` premium excludes `q>10^8`; within that range `q≥200197` has the certified `10^18` premium for the cutoff only. The exact affordable caps use the actual 31-valuation class, not the high-tail relaxation. There is no root in range at Hensel height 8, precluding higher returns; the zero-height class and each lower positive class are explicitly covered. The banned-11 filter forces `q≡1 mod 11` for `q>1000`. The five small pinned bases are imported from the frozen tail census.

The [verifier](VerifyOrigin09Layer.py) reconstructs **42,589** bases, checks the [factor ledger](Origin09Factors.json) against the exact Euler outputs, proves each charged prime, and checks the exact net price after allowing its ordinary supply. No ordinary premium is charged again in that final comparison. For `q∈{89,353,617}`, a forced ordinary owner is partitioned below a certified owner-only tail; each affordable exact even exponent uses distinct certified outgoing primes. The minimum floor is **2400**, but all cross-products exceed the threshold strictly.

This tightens the **origin-only** cap to `α≤5`; it does not eliminate the whole `α=5` layer, `α=1`, either axis, or any whole key or shard. In that next layer, the [small-base verifier](VerifyOrigin05Small.py) independently closes all eight pinned candidates `q≤1000` using [disjoint recursive trees](Origin05SmallFactors.json); the case `q>1000` is outside that verifier’s scope.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/VerifyOrigin09Layer.py
```
