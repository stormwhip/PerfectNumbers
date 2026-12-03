# Complete disjoint band from 2·10^25 to 3·10^25 by stripping

For exactly the [small exterior zero-return emitter origin subcase](Proof.md), **`q<2·10^25`**. The new certificate covers `2·10^25≤q<3·10^25`, disjoint from the [prior upper band](Band30.md). It does not close the broader origin.

## Reconstruct a candidate without enumerating cofactors

At a fixed lower endpoint `L`, put `R_h=min(10^8,floor((W/L)^(1/h)))`. For each possible `d|h+1`, `d>1`, with a surviving [monotone envelope](Cofactor.md), set `A=Φ_d(r)` and `M=⌊Φ_d(R_h)/L⌋`. If a genuine prime `q≥L` has order `d`, then `q|A` and `A/q≤M`. When `M<L`, removing **all powers** of the eligible primes at most `M` from `A` leaves exactly `q`. In fact every prime in `A/q` is removed and `q` itself cannot be removed. Thus each `(r,h,d)` contributes at most one candidate, without having to generate or factor every multiplicative cofactor class. If `d` is prime, only the ramified prime `d` or a prime `1 mod 2d` can occur in `A`; the reusable [strip reconstruction](StripBand.py) uses this filter. For composite `d` it strips all small allowed odd primes, not a prime-index classification. For true `q>h+1`, exact order selects a unique `d`; any overlapping relaxed `(r,h,q)` tuples are deduplicated before pricing. In this band all surviving lengths are prime, so `d=h+1`.

The checker rebuilds 7,387 scoped rows. The full emitter cofactor is 1 for 5,472 rows, 5 for 1,914 rows, and 29 for one row. It discards 6,574 by explicit strong compositeness witnesses, including the lone 29 case. Of the 813 remaining rows, a certified large exterior prime from `(q+1)/2` suffices to exclude 795; the other 18 have smooth Euler output and are excluded by exact pricing of its distinct ordinary owners after dropping the entire small leave-one-out premium. No extra cofactor owner is separately charged, and no Euler candidate needs to be certified prime for these exclusions.

The [cold verifier](Band20.py) checks the [complete ledger](Band20Ledger.json), SHA-256 `d4fabba902d4860eaefdacc72e03318dc4fdc03b77e50e845d2497d52b2929d5` after LF normalization. The independently reconstructed witness-survivor set must equal the ledger exactly.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Band20.py
```
