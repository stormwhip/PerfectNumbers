# Twelve new exact first fibers of canonical (7,24)

For an odd perfect `N ≤ 10^2400` with `7^24 || N` and `19 ∤ N`, put `t = 31280679788951`. The [offline verifier](Replay.py) checks the complete factorization `σ(7^24) = 2551·2801·t`, proves `t | N`, and independently constructs the 43 directly compatible exact values `f = v_t(N) ∈ {2,4,…,86}`. The bare size tail starts at 176; the checker evaluates the intervening legal exponents directly rather than using 86 as a bare tail. `t ≡ 3 mod 4` cannot be the Euler prime.

The [historical replay](../../UnifiedEvening2400/B/Cross.py) covers `{76,84,86}`; this verifier rechecks those same three values from the pinned [donor packet](../../AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34v2.json.gz). The new certificates close the following additional exact values, each independently conditional on the fixed canonical prefix:

| `f` | Forest roots | Owner edges | Floor of integer bound's base-10 logarithm |
|---:|---:|---:|---:|
| [38](Forest38.json) | 10 | 52 | 2510 |
| [44](Forest44.json) | 10 | 57 | 2407 |
| [48](Forest48.json) | 6 | 203 | 2401 |
| [50](Forest50.json) | 3 | 0 | 2576 |
| [54](Forest54.json) | 13 | 35 | 2598 |
| [56](Forest56.json) | 6 | 97 | 2412 |
| [62](Forest62.json) | 11 | 16 | 2589 |
| [64](Forest64.json) | 9 | 14 | 2606 |
| [68](Forest68.json) | 6 | 12 | 2541 |
| [70](Forest70.json) | 5 | 52 | 2401 |
| [74](Forest74.json) | 9 | 12 | 2423 |
| [80](Forest80.json) | 9 | 0 | 2446 |

Coverage is **15 of 43**, with **28 first values open**. No complete key or shard is claimed. In particular, the `(7,24)` key shares `P7_I00002` with `(7,4)`.

## Bounds and proof checks

For fixed rows `(7,24),(t,f)`, let `X=7^24 t^f`, `S=σ(7^24)σ(t^f)`, and let `D` be `S` stripped of all factors 7 and `t`. Because both exact exponents are even, `S` is odd, and the compulsory baseline is `XD | N`. Explicit roots are proved prime, divide `D`, and are charged only after subtracting their existing powers in the baseline. Unknown cofactors need neither complete factorization nor assumed primality. A verified owner forest gives each non-root at most one parent and an acyclic rooted path. Its edges activate only upon actual divisibility of the corresponding admissible divisor sum. An exact-valuation head is followed by the monotone bare-power tail. Enumerating the possible locations of at most one Euler prime gives a lower bound for all extensions of each exact prefix.

The checker requires both the [Compose recurrence](../../Nov25/Compose/Compose.py) and the [separate absence-aware recurrence](../../Night2400/A/MaskedForest.py) to produce the **same exact integer**, strictly larger than `10^2400`. The displayed floors are not used as the acceptance threshold. Every new prime outside the deterministic 64-bit range has an embedded ECPP chain checked by the [V22 primality verifier](../../ProofTreeV22/BigPrime.py); no discovery dependencies are needed to replay. The [cold receipt](Receipt.json) binds exact domain, inherited floors, packet hashes, new coverage and remaining values.

```sh
python -I -S -B Research/Dec04Frontier2400/Root724/Replay.py
python -I -S -B Research/Dec04Frontier2400/Root724/Replay.py --new-only
python -I -S -B Research/Dec04Frontier2400/Root724/Tests.py -v
```

## Discovery and limits

The initial [V22 probe](Search.py) returned verified `OPEN` on all 40 historical residuals (default search cap 50,000 nodes and 10 seconds per invocation). It closed no fiber; for example its `f=82` tree still had 254 open leaves. The successful route used [cyclotomic/donor discovery](Explore.py), then [witness-driven growth](Grow.py) and [compaction](Compact.py). Growth factors outputs at minimizing branches and proposes additional priced components. Because adding owners changes which factors are stripped from all other outputs, neither growth nor pruning is presumed monotone: both recompute the entire bound. PARI generated fresh ECPP chains, but acceptance independently checks their arithmetic. At `f=82` the frozen historical forest only priced to floor 2312, and tested growth did not improve it past the bound; the residual large composite was not treated as a prime. These are search limitations, not counterexamples.
