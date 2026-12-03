# Scoped bounds for `(31,2):h192` and `(3,12):A/B`

The [read-only verifier](Replay.py) reconstructs all 598 directly compatible `v₃` at exact `31²,331^192`, using and pinning the [historical domain](../../FlashOvernight2400/Keys312/certs/NewRoots312.json). It removes the three [previously verified](../../FlashOvernight2400/Keys312/Proof.md) local exclusions from 410 historical opens, then independently proves five more. Exactly **402 of the 407** locally open coordinates remain in this frozen inventory. Neither the whole first value 192 nor any key or shard closes.

| Exact `v₃` | Reproduced prior same-cell floor | New strict floor | Named roots (multiplicity one in compulsory `D`) |
|---:|---:|---:|---|
| 1460 | 2398 | **2439** | 438301, 12364016389 |
| 1446 | 2350 | **2427** | 96208295171 |
| 1428 | 2338 | **2419** | 82883, 2912303 |
| 1426 | 2337 | **2426** | 362459, 3102299, 74316638819 |
| 1408 | 2317 | **2438** | 182007487643 |

For 1460, the earlier bound is the [published](../../FlashOvernight2400/Keys312/Proof.md#L86) near miss, reproduced by the frozen single-root LCM routine. Other prior values are reproducible comparisons from the archived [same-cell ledger](../../FlashOvernight2400/Keys312/Close.json), not claims of global prior optima. All new bounds are ordinary/Euler-aware integer forests, with **zero owner edges**, checked in two independent implementations. Candidate labels come from public ledgers but are all re-proved prime and forced at the exact index before pricing.

At 1460, `Q=12364016389` alone gives floor **2434**. An odd exponent on `Q` would force forbidden 11 through `(Q+1)/2`, and exponent 2 forces forbidden 7. For exponent 4, take the LCM with its actual geometric output; all even exponents ≥6 are excluded by the bare power after stripping the one prepaid copy. These two direct bounds have floors 2434 and 2414, without a parity reserve. The second root `438301` is forced only at 1460 among the frozen 407 opens; `Q` also occurs at 486, with exact multiplicity one but forest floor only 1505. Nearby exact coordinates do not inherit either root just by proximity. Of four other nearby harvested candidates tested without further discovery (1470, 1422, 1400, 1398), none was strict.

For scope comparison, the `h192` bare parent floor is 971 and the minimum historical arithmetic floor over the frozen remaining exact cells is 1220. Neither can be replaced by a selected-cell floor of 2439. The bare 1460 cell is floor 2363, but that is not the stronger same-scope prior comparison.

## Fixed-Euler `(3,12)` terminals

The replay reproduces the [established branch prices](../../DualKeyBreakthrough2400/G/Full.md#L77-L91) with Euler `797161^1` fixed. These terminals are distinct from `(3,6)`.

| Branch (exact `v₃₉₈₅₈₁`) | Bare floor | b-free scalar/joint floor | Floor of `log₁₀(cap / bound)` | Conditional floor at `b=0` |
|---|---:|---:|---:|---:|
| A (102) | 1154 | 1709 | 690 | 2291 |
| B (108) | 1221 | 1809 | 590 | 2425 |

The old table reports **digit count** for the final column (2292 and 2426), not floor. `b` counts target units supplied by primes dividing the anonymous compulsory block. The unconditional comparison minimizes the joint bound over `b`; the B result only forces `b≥3`, so its `b=0` bound does not close B. The [current ledger](../../UnifiedEvening2400/Lattice/SmallKeys/README.md) also rules out too few ordinary high bases, but does not make those candidate emitter bases forced prime owners of the exact residual block. No named prime divisor of either fixed A/B block is authenticated in the reviewed ledgers; no same-forest weighted gain or A/B exclusion is claimed here. The audited finite LCM/small-factor rules and price calculations are used as lower bounds, not as feasibility witnesses or optimality claims.

The [receipt](Receipt.json) pins the exact residual and numeric comparisons. The [tests](Tests.py) cover the full inventory, a tampered root label and the non-strict A/B comparison.

```sh
python -I -S -B Research/Dec04Frontier2400/Scope31H192/Replay.py
python -I -S -B Research/Dec04Frontier2400/Scope31H192/Tests.py -v
```
