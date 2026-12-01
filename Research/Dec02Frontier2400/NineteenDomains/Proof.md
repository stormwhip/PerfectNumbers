# Root 19: independent exact-domain increments

Frozen HEAD `b432094fc9f9811f2a35c4e36bad1884f19ba519`. Throughout assume an odd perfect number `N <= 10^2400`. This packet proves only the exact cells or linear-Euler levels in [Certificates.json](<Certificates.json>). No full key or new shard closure. The separate coordinates and denominators below are not interchangeable.

| Scope | Before | New exclusions | Remaining |
|---|---:|---:|---:|
| `(19,30)` exact cells in four open true `v_T` fibres | 177 | 23 | 154 `(40/9/48/57)` at `f=1/2/12/18` |
| `(19,46)`, first `v_q=6`, exact `(v_A6,v_D)` | 45 | 4 | 41 |
| `(19,46)`, first `v_q=12`, exterior Euler exponent one, `(v_19(π+1),v_q(π+1))` | 222 | 3 | 219 |

For `(19,30)`, `T=σ(19^30)` and each second pivot is the one in frozen `Keys1930`. Exactly 19 other first fibres are previously excluded; the four remaining were 214 cells, of which 37 were previously excluded. For `(19,46)`, `q=σ(19^46)`, `A6=2247860239402417332211`, `D=1252106774386973`. The history checks in `FinalNight2400/TenNext/Verify46.py`, `VerifyAlternate.py`, and `VerifyDOne.py` were cold-replayed with exit zero: they exclude `v_A6=30..38` (even) for all Euler positions/exponents, and all 24 unwanted `D` values including `D¹`, respectively. The resulting complete necessary rectangular cover is `14*17=238`, not 779; prior 181+12 exclusions yield 45. The `q^10` domain is not modified in this packet. Its frozen all-Euler high-end `A10≥22` proof likewise leaves `1534` directly live exact cells in the reduced rectangle; the separate `alpha>=5` price layer there leaves 560 and is not an unconditional closure of the omitted 974.

## Exact-cell certificates

The stock `forest` proofs replay the exact same integer bound by two recurrences (`Compose.Forest` and `PivotCheck.exact_leaf`) and independently validate every node. Fresh factors above 64 bits include the 1981-bit prime factor in `(19,46),q^6,(28,2)`, with an 84-row ECPP chain. PARI/GMP-ECM were discovery only. Other large vertices come from frozen checked banks, and small primes receive deterministic 64-bit Miller–Rabin checks. Forest edges are suggestions: a child is accounted for only when its actual exact odd sigma divides by that child, with exact valuation.

`strength` proves selected `(19,30)` cells using the same support-disjoint accounting with two exact refinements:

1. **Local capacity/abundance.** The exact fixed prefix has odd sigma product `S`, and exact `v_p(N)=e` on each fixed row. Thus every separate outside emitter has `v_p(σ(r^f)) <= e−v_p(S)`. Discard any exponent violating this bound. For abundance, remove each root from the fixed distinct-root product when its actual exponent is being tested; combine the lower bounds for all other compelled roots with the exact candidate I(r^f). For even `f` allow the greatest possible single Euler discount among other roots; for odd `f` allow none. Also use this reasoning without a candidate to prove individual absent primes by multiplying by the minimum compatible abundancy of that extra prime, conditioning on Euler being at it or elsewhere. Every test is exact rational and every tail remains a monotone bare-power lower bound.
2. **Rough-block parity.** Strip the entire rooted support from `D`, leaving `U`. In every actual branch the forest's other prices are supported on primes outside `U`, because every forest vertex and fixed row is coprime to `U`, and every residual sigma has the full `D` support stripped. Thus the forest bound with baseline factor `U` omitted prices `N` outside support `U`. Group overlapping cyclotomic factors and check by gcd and product that the resulting blocks give a pairwise coprime exact partition of `U`. Every nonsquare block without Euler yields one extra factor at least its trial-certified least-factor floor. A block congruent to 3 mod 4 always yields one such non-Euler odd-valuation prime even if Euler divides the block. In the Euler-in-forest case multiply the optional-Euler forest bound by all the block floors. Otherwise use the all-even forest bound times all floors except at most the largest droppable one. If Euler is already fixed, multiply by all floors. Taking the smaller bound when the location is unknown gives an unconditional exclusion of that exact cell. No numerical-gcd argument about two lower bounds is used; disjointness is of the actual prime supports. No squarefreeness assumption is made.

## q^12: finish the three highest constrained levels

Set `X=19^46 q^12`, `Z=σ(q^12)=Φ13(q)`, `ell=2·19^a·q^j−1 <= π`. By frozen `Verify46.py`, Euler is exterior to `Z`, linear, and every viable pair is in the stated 222-element level set. For each of `(38,10),(39,10),(40,10)`, outside emission is impossible because `X Z ell ceil(2ell/3)>B`. An internal emitter costs an extra factor `t=r^(v_r(N)−v_r(Z))` with frozen `Balance.lower` as a certified lower bound. This extra factor is supported on `Z`; the mass `M` composed of the remaining ordinary primes outside `X Z π` is coprime to that support, is an odd square, and obeys `M <= floor(B/(X Z ell t_min))`. The three caps are `17235527,47743,132`.

The script checks `Z` has no prime divisor `<=10^6` by testing exceptional primes and all `1 mod 26` candidates. If `k=floor(log_(10^6+1) Z)`, then `Z` has at most `k` distinct primes and the exact rational ratio of all components on that support is between 1 and `(1000001/1000000)^k`, no matter how much their valuations grow. The Euler ratio lies between 1 and `(ell+1)/ell`. Consequently for every candidate square `M`, the exact interval `[I(X)I(M), I(X)I(M)(1000001/1000000)^k (ell+1)/ell]` must contain 2. Exact replay considers respectively 1967, 103, and 6 squares coprime to `XZ`, even allowing possible multiples of `π` (a safe superset), and rejects every square. Distinct support, not the full unknown factorization of `Z`, is what permits multiplication of the lower and upper bounds. All 219 other levels remain open in this packet.

## Replay

Run this script under stock Python 3.11+, no site packages, no network, no factor discovery:

```text
python -I -S -B -X int_max_str_digits=0 Verify.py --repo <frozen-baseline-checkout>
```

For the frozen (19,30) 37-cell partition and (19,46) high-end / D projection arithmetic also replay:

```text
python -I -S -B -X int_max_str_digits=0 Verify.py --repo <frozen-baseline-checkout> --history
```

From the repository root, use `python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/NineteenDomains/Verify.py`, which locates the frozen-path dependencies in this checkout. Add `--history` for the earlier layers.

Co-located sources: [Verify](Verify.py), [frozen adapters](FrozenCore.py), [strengthened forest core](StrengthCore.py), [abundance scan](AbundanceTwelve.py), and [certificates](Certificates.json).
