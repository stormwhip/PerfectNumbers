# Height-four cofactor envelope and remaining workload

In the [small exterior zero-return linear emitter subcase](Proof.md), the [height subdivision](HeightSix.md) and [upper cutoff](Band20.md) leave only `h=4` throughout `10^23≤q<2·10^25`. Put `n=Φ₅(r)/q` and `R=floor((W/Q)^(1/4))` for a lower endpoint `Q` in that interval. Then `n≤floor(Φ₅(R)/Q)`. Since `r` is odd and `q≡1 mod4`, `n≡1 mod4`. The factorization of `n` can use at most one 5 and otherwise only primes `1 mod10` other than banned or fixed targets. These constraints are independent of `r`; the [profile tool](CofactorProfile4.py) counts them using a least-eligible-factor recurrence, with repetitions of unramified primes allowed.

| Lower endpoint `Q` | Raw upper bound on `n` | Multiplicatively admissible `n` |
|---:|---:|---:|
| `10^23` | 1,257,333 | 18,051 |
| `10^24` | 12,573 | 240 |
| `2·10^24` | 3,143 | 68 |

The actual strip-filtered workload is smaller but not concentrated solely at cofactors 1 and 5. Across the full interval, the streamlined segmented sieve gives **33,555 scoped rows**, **15,357 strong-test passes**, and **2,048 cofactors among those passes** (3,170 among all scoped rows). Cofactors 1, 5, 41, 61, and 101 account for 4,666, 1,698, 992, 482, and 385 passes respectively. The previously proved abundance residue filters remove 96 passes. The canonical row digest before those old filters is `ca93cf694e540c4cceb67132f9f7c70ddcf55f6d2f5c4f48861710c397b4c1ac`. No strong-test pass is claimed prime, and these counts do not close the interval.

The [cofactor pricing experiment](CofactorPrice4.py) uses the forced ordinary owners dividing `n`, separately from the emitter and exterior to the fixed blocks. It drops the whole small premium before pricing these owners. The resulting product is independent of `r` after `n` is fixed, so a single check at `r_min=first r with Φ₅(r)≥nQ` and `q=Q` suffices for an entire cofactor class whenever the inequality is strict. A row-specific check is made only when that cofactor-wide test fails. This does not use `q+1` or its factorization. The quantitative result is weak: after the 96 residue removals, the cofactor-wide test excludes **66 rows in 52 classes**, and the row test excludes **five more**. **15,190** rows remain in **1,992** cofactors. Thus losing the full small premium to buy the cofactor alone is not an effective route to full closure. The joint prefix test (`--prefix 997`) combines the known factorization of `n` with only the valuations of primes at most 997 in `(q+1)/2`. A shared owner is charged once at the even exponent required by the **sum** of output valuations. The already-paid emitter is skipped, and owners whose exact net minimum is below one are left in the ordinary loss bank instead of being charged. For these selected small owners the whole small premium is again dropped. This rules out **453 further rows**, disjoint from the 96 previously proved residue removals and the 71 cofactor-only exclusions, leaving **14,737** rows among 1,823 cofactor classes. It needs neither factoring the remaining Euler output nor claiming it prime.

The optional `--prefix 997 --large` test additionally tries the remaining Euler-output quotient for cofactors 1 and 5 only. It must lie strictly between `10^8` and `2^64`, pass the deterministic 64-bit primality theorem and exteriority checks, and strictly exceed the exact budget at its ordinary net price with the small premium retained. This gives **172** large-satellite exclusions (142 at `n=1`, 30 at `n=5`), seven overlapping the 453 joint-only exclusions. The combined test therefore excludes 165 additional rows, leaving **14,572** not priced by these selected certificates over the original interval (before applying the subsequently proved [upper bands](Band14.md)). No probable-prime remainder is accepted, and this is not an upper cutoff for `q`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/CofactorProfile4.py
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/CofactorPrice4.py --prefix 997
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/CofactorPrice4.py --prefix 997 --large
```
