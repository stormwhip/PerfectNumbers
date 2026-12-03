# P19_I00009 — partial proof, not a shard closure

**The implication remains unproved by this packet.** Work throughout with `σ(N)=2N`, `v19(N)=30`, `N≤10^2400`. An even perfect number cannot have `v19=30`; for odd `N`, Euler's form has exactly one prime and exponent both `1 mod 4`, and all other exponents are positive even. The [main ledger](../../StudyDec02/Key11x6/OpenFrontier.json) is unchanged.

## Exact scope and partition

The prime `T=(19^31−1)/18` is forced. For fixed rows write `X=∏p^e` and `D=odd(∏σ(p^e))/gcd(X,odd(∏σ(p^e)))` after testing fixed-base oversupply. Then `XD∣N`. Splitting a forced prime `r` starts from its prepaid exponent `c=v_r(D)`; the bare size cost at `e` is `XD·r^(e−c)`. All exact splits preserve the inclusive boundary and reject only verified Euler incompatibility, oversupply, strict size excess or strict abundance excess. Independent [partition reconstruction](G/Rebuild.py) verifies primes, integer tails and historical certificate sets. A canonical root 19 needs no earlier-root exclusions.

The original 23 first values reduce to `f=v_T(N)∈{2,12,18}`. The reconstructed second rows have sizes `1/32/20`. With the new whole-cell exclusions `(12,72)`, `(12,78)`, `(18,9)`, `(18,13)`, `(18,32)`, `(18,34)` and `(18,48)`, their complement is `1/30/15`, or **46 open second rows**. All other new exclusions are nested inside those rows. See [Coverage.json](Coverage.json) for the precise parameters.

## New complete original h6 triples

Within `f=2,h=6` the historical proof leaves 23 exact triples `(anchor exponent, secondary prime, secondary exponent)`. The new proofs exclude precisely the following six at the original-triple level:

| Original triple | Mathematical certificates |
|---|---|
| `(2,719850697,10)` | [Stock V22 replay](A/Replay.py) of all six forced-owner children, 52,210 closed leaves; [independent coverage](G/CheckX10.py) |
| `(16,187304926621,16)` | Historical [137 exact domain](G/Anchor137.py), four new [native slices](A/Readme.md), [v137=40 joint prices](F/Slice40.py), [v137=10 hybrid](F/Slice10.py), and [v137=6 exact Euler balance](D/H6.md) |
| `(16,187304926621,18)` | Same historical exact domain, [v137=10 hybrid](F/Slice10.py), [v137=4,6 outer/inner Euler exhaustion](D/H18.md) |
| `(22,47,16)` | [Exact hybrid](A/Hybrid22.py) with 13 native children, 10 price children and [independent separation of the two difficult priced branches](F/Anchor22Audit.py) |
| `(2,719850697,40)` | [Complete prepaid direct/reciprocal CRT](A/Anchor2X40CRT.md), 2,940,490 classes and 22 exact divisions; all Euler alternatives excluded |
| `(2,719850697,42)` | [Same exact CRT method, separate receipt](A/Anchor2X42CRT.json), 3,279,282 classes, all intervals empty |

None of the nested slices is credited twice. Two original anchors (2 and 22) still have 11 and six triples, respectively. [Independent audit](G/Report.md) describes the coverage provenance. [Checkpoint](Checkpoint.md) lists disjoint follow-up obligations and resumable artifacts.

## Whole-cell exclusions for f12 and f18

For `(12,72)` the [whole-cell binder](B/Close72.md) independently enumerates the 23 possible primary heights of `854308671269`, then all 16 secondary heights of `40043070799` where the primary height is 2. In the last descendant, both exterior carriers are excluded. The last 22 windows satisfy no divisor-pair product even modulo the square of their common progression modulus; an [independent exact floor-sum replay](B/H72V2Child2Phi13Square.md) also gives zero in every window.

[The f12 certificates](B/README.md) fix small-prime absences on eight cells and reduce `h=78` to five exact heights `v854308671269∈{2,4,6,8,10}`, each now excluded by its own replayed argument. The combined [whole-cell binder](Close78.py) checks the five exclusions against the stock owner cover; see the [checkpoint](Checkpoint.md) for the exact proof chain. [The f18 certificates](C/Readme.md) restrict the Euler position and support. In `h=48`, [strict Euler classification](C/Linear.py) excludes all but the exterior linear alternative. The inherited reserve and complete finite scans leave six exact coordinates. The [reciprocal CRT proof](C/Emitter48Reciprocal.md) excludes all six: 131,858 necessary emitter classes have an empty direct or complementary interval. Independently, [the compact proof](C/Close48.py) uses the additional prepaid-cost bound to restrict the emitter below its receiving modulus. It closes all 37 directly recalculated reserve windows without scanning Euler candidates, covering 8,659,916 lifted classes. The two arguments exclude the whole `(18,48)` second cell.

In `(18,32)`, the [full secondary factorization](H32Paid.md) allows all prime factors of `σ(42409^32)` to be priced as named owners. This strictly excludes named or anonymous nonlinear Euler and leaves no interior linear position. No named or fresh emitter is affordable. For the sole anonymous carrier, the top-up bound forces an ordinary emitter prime below its return modulus. [The complete CRT check](H32Topup.py) excludes all 60 merged returns and their 2,164,340 classes.

In `(18,34)`, [five certified factors of the peeled `Φ35` output](C/H34Closure.md) give the strict named/nonlinear floor 2738 and no anonymous interior linear position. The exterior projection leaves eight windows, all for the `Φ19(T)` carrier. Exhausting their 981 odd multipliers and the 19 primitive-order paths for the four Fermat passes leaves no emitter or unknown class. [The stock binder](C/H34Closure.py) replays both parts.

In `(18,13)`, Euler is already fixed at `42409^13`. An exact abundance argument rules out 3; full factorization and ordinary-return prices constrain the mandatory `108968620845142283` to exponents `{2,4}`. The [cold two-height split](C/H13Split.py) then authenticates both new sigma products and excludes them at floors 2479 and 2554. This closes the original cell, not merely a surviving linear role.

The analogous [fixed-Euler proof for `(18,9)`](H9F18.md) derives `3∤N` and leaves exactly three affordable exponents `{4,6,10}` for mandatory `3387025885365091`. Full offline factor certificates cover the three output products; the [binder](H9Closure.py) reprices them at strict floors 2530, 2501 and 2995, leaving no open branch.

## Offline verification

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Verify.py
```

This replays the newest original-triple deductions and regenerates their exact set difference. `--cold-baseline` repeats the inherited stock cover; separately replayed historical price and tree evidence is itemized in the [audit](G/Report.md). WSL/Linux `--cold-h48` also invokes G++/GMP to rebuild and scan the latest short h48 windows. The [replay receipt](ReplayReceipt.json) distinguishes completed checks from open obligations. Neither exit zero nor a valid partial packet asserts the target theorem.
