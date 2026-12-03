# Two exact `(19,46).q10.f12` exclusions: h218 and h216

The [standard-library checker](Replay.py) separately excludes odd perfect `N≤10^2400` with exact components `19^46`, `Q46^10`, `4098026841288271^12`, and `23^h` for `h∈{218,216}`, `Q46=(19^47−1)/18`. The seeds are rederived and authenticated; there are no added bans, assumed Euler positions, or reliance on the closure of another cell. These are two exact cells, not the f12 row or its parent.

| Exact h | 23-deficit | Nonlinear lifted roots | Wide linear calls | Historical h212 / h210 lattice / h210 direct bands | Total direct probes | Linear exterior raw terms |
|---:|---:|---:|---:|---:|---:|---:|
| 218 | 217 | 1,169 | 73 | 660 / 0 / 3 | 28 | 0 |
| 216 | 215 | 1,169 | 75 | 733 / 94 / 7 | 389,019 | 15 |

The nonlinear sieve has zero exterior terms and no unresolved internal candidate for either seed. The exterior linear price uses pairwise coprime arithmetic blocks, charged only once. For h218, the extracted prime powers are `877`, `7`, and `79^2`; the even 79-valuation has **no** completion multiplier. For h216 they are `29`, `5336717`, and `79`, all with odd valuation. Certified exact powers are stripped before charging the residual square completion; the resulting block price is compared against, not multiplied by, the original block bound. Of the 15 exterior terms at h216, fourteen exact-depth terms are composite by base-2 Fermat failure, and one belongs to a deeper return (the depth-137 window is checked separately).

The full linear internal scan replays only the [authenticated h212/h210 progression archives](../../ProofTreeV22/Lattice210.py) at matching coordinates. Historical `f16` conclusions are not imported: only divisor-free interval evidence, and checked direct overlaps, is used on the new exact seeds. The order-11 restriction is proved by coprimality with `11(Q46−1)` and exact modular exponentiation. Neither cell uses any h208-and-later certificate or needs fresh lattice discovery.

The [f12 inventory check](Inventory.py) removes 16 V22 historical cells and these two exact exclusions from 122 heights in frozen Dec02 coverage: **104 scoped f12 heights remain**. The separately tracked f16 count does not change.

## Screening which motivated the pivot

The requested lower f16 cells were scored with the existing exact exterior prices, verified order-CRT nonlinear screening, and [dyadic workload forecast](../NeighborScreen/Forecast.py). None is a comparable cheap full-cell target:

| f16 height | Raw linear exterior after parity | Open nonlinear intervals (max width bits) | Fresh Φ11 linear gaps (max width bits) | Tiles counted at cap 512 / truncated gaps |
|---:|---:|---:|---:|---:|
| 178 | `394540776818693482585412708494893705627550691` | 9 (42) | 34 (474) | 10,229 / 19 |
| 176 | `190128968889034801753540011658067433169841060628` | 11 (53) | 39 (483) | 12,794 / 24 |
| 172 | `15599878583569006065283638218123691301890923856787032836592672977309` | 16 (76) | 49 (505), plus four foreign windows | 18,096 / 34 |

The exploratory [alternate-row screen](Scan.py) and [internal forecast](Forecast.py) also identified f10.h232: zero nonlinear or internal residual gaps, but 9,039,798,193,832 raw linear exterior terms. It is not claimed. No lattice-discovery jobs were launched.

```text
python -I -S -B Research/CHGN2400/AlternateQ10/Replay.py 218 216
python -I -S -B Research/CHGN2400/AlternateQ10/Inventory.py
```
