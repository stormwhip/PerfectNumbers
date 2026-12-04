# A directed receiver-price continuation on the real `(3,12):B` frontier

**Conditional closure, not a key or shard closure.** Take an odd perfect `N ≤ 10^2400` with `v₃(N)=12`, `v₃₉₈₅₈₁(N)=108`, `v₇₉₇₁₆₁(N)=1`, and `7,11,13,19,31 ∤ N`. Here `797161` occupies the Euler slot. In the [22-way disjoint V22 road](../../ProofTreeV22/RoadB.py), the children named **53, 59, 61, 67 and 71** are impossible. Child `r` requires `r|N` and forbids every earlier candidate, not every smaller integer or every smaller prime by assumption. The [old replay](../../ProofTreeV22/RoadBChildren.py) closes `73,79,83,89,97,101,103,107,109`. The five new children leave **8** siblings: `5,17,23,29,37,41,43,47`. Prefix `B`, the other `(3,12)` prefixes `A,C`, the exact key and shard `P3_I00007` remain open. No ledger was modified.

## Reproduce

From the repository root, with assertions enabled:

```sh
python -I -S -B Research/OpenSourceSolverResearch/Closure/EdgePilot.py
python -I -S -B Research/OpenSourceSolverResearch/Closure/Tests.py -v
```

The verifier imports V22's directed integer log intervals and complete ordered road, and cold-replays the old nine witnesses before testing disjointness. The price computation requires no producer output, search executable, factor hints, float arithmetic or network. Every charged sigma factor comes from a full exact valuation by sieved trial division, or a residual proved prime by deterministic 64-bit Miller–Rabin. The proof does not require complete factorization. It reconstructs the exact supplied deficits `j_total=107` at `398581` and `s_total=12` at `3`; the latter is signed. All possible tail rows with positive reduced gain are checked by V22's exhaustive lifted-root menu; the same bounded census is applicable because `μ≥1211` and `η≤0`. Unlisted tail rows are nonpositive. An ordered child that results from the origin road must nevertheless have its mandatory row scored even if it is negative.

| Ordered child | μ | η | Strict directed margin |
|---:|---:|---:|---:|
| 53 | 1850 | 0 | 137,549,024,415,963,190 |
| 59 | 1600 | −250,000,000 | 27,891,946,763,998,592 |
| 61 | 1600 | −400,000,000 | 142,836,472,217,157,376 |
| 67 | 1420 | −800,000,000 | 85,552,447,920,878,336 |
| 71 | 1420 | −800,000,000 | 302,022,183,773,038,760 |

## Why the bounds apply to entire ordered children

With `P=398581`, write a row's adjusted mass as `ln(r^a/P^(2j))`, where `j=v_P(σ(r^a))`, and signed abundance as `ln(σ(r^a)/r^a)+η·v₃(σ(r^a))` in V22's directed units. The adjusted total is at most `ln(⌊10^2400/X⌋/P^214)` where `X` is the exact fixed power product. Sum the scaled upper reduced scores over all rows, comparing to the required directed lower `ln(2/I(X))+12η` less the weighted budget. Each base contributes only one actual exponent. At small explicit exponents the exact abundancy can replace the larger limiting `r/(r-1)`; larger classes retain their cheapest directed cost under the same `v₃` and first banned conclusion. All forbidden outputs are screened by exact order or actual sigma. Missing candidate evidence in discovery is never a terminal.

A charged receiver `f` is not a retained standalone option, an exact row, or the mandatory present base. It has no affordable positive `P` return, checked by the order modulo `P`, `a+1<P`, and LTE. Its signed term at `3` can safely be discarded only in the upper direction since `η≤0`. Every explicit retained sender row with `n=v_f(σ(r^a))>0` has `v_f(N)≥n`. If multiple retained senders can charge `f`, their measured `n` add; because `v_f(N)` is at least 2 and at least their sum, charging `n·(μL_f−ceil(DEN·U_f/2))` to each is safe. If just one retained sender can charge `f`, take the rounded-up even exponent, and for 59/61 exclude smaller even heights individually whose precise sigma contains an inherited forbidden prime or the already saturated `797161`. This derives a stronger mass lower bound at `f` with the same single abundance allowance. Whenever an optional sender has nonpositive raw score its omitted emissions can only increase actual receiver valuations and do not invalidate these lower bounds. Standalone receivers are omitted only after their entire score is known nonpositive or outside the retained tail. Receiver choices and directed margin are recomputed without trusting a solver.

For 53, a unique first receiver `f` may also be assigned a globally reserved second receiver `g`. If its actual exponent equals its least admissible even exponent `a`, a tested nonzero `v_g(σ(f^a))` gives the same one-receiver price at `g`. If its exponent is instead at least `a+2`, buy no second receiver and use only the extra `2μL_f` on `f`. Use the **minimum** of these alternatives. The selected second receiver is disjoint from all retained options and first receivers, is checked to have no affordable `P` return, and is reserved for at most one first receiver across all exponent choices; otherwise no charge is made. This is a disjunctive strengthening, not an assumption that the first receiver has any exact exponent.

[Probe.sh](Probe.sh) is a discovery-only control: with the documented five-second, 30,000-node, depth-22 settings, stock V22 independently returned `OPEN` on all 13 historically open children. The receiver cut is not an assertion about exhaustive V22 performance or a proof of the remaining eight cases.

## Frontier audit

The active [main ledger](../../../StudyDec02/Key11x6/OpenFrontier.json) has 3,040 closed shards, 32 open, 39 keys, and 26 singleton shards, while the older [V22 import](../../ProofTreeV22/Frontier.py) reads the pinned 3,038/34/41 baseline; its explicit exemptions are not an exhaustive current scope catalogue. Root `(3,12)` is a singleton in the active ledger and has just the [three exact historical prefixes A/B/C](../../FlashOvernight2400/Keys3/Residual312.json), though their difficulty differs. `(31,2)` has fewer first fibers than many keys but unresolved deep scope (e.g. [398 `h=192` exact cells](../../Dec04Frontier2400/Readme.md#L153-L155)); `(19,46)` has only three first heights but large [second grids](../../DualKeyBreakthrough2400/F/Report.md) on every height. `(13,6)` is a singleton with 30 open first fibers and [prior negative V22 batches](../../Dec04Frontier2400/Readme.md#L149-L159). `(7,24)` has [23 open first fibers](../../Dec04Frontier2400/Root724/UnionReceipt.json#L106-L129) and shares `P7_I00002` with `(7,4)`, so closing this key alone would not close the shard. The `(19,30)` head has a newer [merged PR #36](https://github.com/stormwhip/PerfectNumbers/pull/36) with [46 remaining whole second cells](../../P19I00009/Checkpoint.md#L3); it was not repeated here. The GitHub open-PR query returned no active requests at audit time. The separately assigned `(7,18)` was not searched.
