# P19_I00009 — partial proof, not a shard closure

**The implication remains unproved by this packet.** Work throughout with `σ(N)=2N`, `v19(N)=30`, `N≤10^2400`. An even perfect number cannot have `v19=30`; for odd `N`, Euler's form has exactly one prime and exponent both `1 mod 4`, and all other exponents are positive even. The official [main ledger](../P19I00006/OpenFrontier.json) still lists this shard as open.

## Exact scope and partition

The prime `T=(19^31−1)/18` is forced. For fixed rows write `X=∏p^e` and `D=odd(∏σ(p^e))/gcd(X,odd(∏σ(p^e)))` after testing fixed-base oversupply. Then `XD∣N`. Splitting a forced prime `r` starts from its prepaid exponent `c=v_r(D)`; the bare size cost at `e` is `XD·r^(e−c)`. All exact splits preserve the inclusive boundary and reject only verified Euler incompatibility, oversupply, strict size excess or strict abundance excess. Independent [partition reconstruction](G/Rebuild.py) verifies primes, integer tails and historical certificate sets. A canonical root 19 needs no earlier-root exclusions.

The original 23 first values reduce to `f=v_T(N)∈{2,12,18}`. The reconstructed second rows have sizes `1/32/20`. With the new whole-cell exclusions `(12,72)`, `(12,78)`, `(18,9)`, `(18,13)`, `(18,32)`, `(18,34)` and `(18,48)`, their complement is `1/30/15`, or **46 open second rows**. All other new exclusions are nested inside those rows. See [Coverage.json](Coverage.json) for the precise parameters.

The original catalog row is a **divisor** shard, with `31 | (v19(N)+1)`, not an exact-exponent definition. The lower bound `19^a σ(19^a) ≤ N` for even `a=v19(N)` leaves precisely `30,92,…,898`, with strict tail at 960. [The shard replay](ShardBaseline.py) recomputes those endpoints, all three Teichmüller cuts, and the tree at exponent 92. It separately checks the exact differences in the pinned Evening/Night historical ledgers and verifies the current singleton incidence. This does not replay the arithmetic of those entire historical batches. After removing their certified exponents only `(19,30)` remains.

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

## Continuation on main 18eececb

The overall key and shard remain open. In `(18,28)`, the [whole-cell binder](Continuation/C/Verify.py) proves the forced primary owner has exact spectrum `{1,2,4}` with strict bare tail 10. The first case fixes Euler; the last admits a direct two-target strict bound. At height two, the three-target proof eliminates named/nonlinear Euler and all interior/exterior linear alternatives, releasing at most the actual emitter's prepaid block. Independent replay rebuilt the owner spectrum and confirmed the empty complement. This is one whole second cell, distinct from the seven historical exclusions.

The same [f18 binder](Continuation/C/Verify.py) closes `(18,26)` after authenticating the two final factors of its secondary output. The next forced owner has exact spectrum `{1,2,4,5,6,8}` and strict bare tail 18. Four heights contradict strict abundance, height six closes under two targets, and height four under three targets, with all linear roles empty. It also closes `(18,24)` by exhausting `{2,4,6}` (strict bare tail 16). The height-two proof uses the newly completed, offline-authenticated factorization of the owner's square output. The [h22 whole-cell binder](Continuation/C/H22Whole.py) follows two successive mandatory squares to a third forced-owner spectrum `{1,2,4,5,6}`. Both earlier axes leave only height two. On the third axis, four heights fall under the exact two-target proof and the square under the three-target proof, including every Euler position. No branch of `(18,22)` remains.

The [h50 binder](Continuation/F/H50.py) exhausts seven leaves on two authenticated forced-owner axes. At the only two leaves needing the full exterior projection, every named, genuinely free, and captive anonymous emitter alternative is empty. This closes `(12,50)`.

The [h64 binder](Continuation/F/Close64.py) uses authenticated forced owners with exact heights `{2,4,6,8,10}` and, at primary height two, `{2,4}`. It checks all six leaves: either a compulsory prime has no legal role or all Euler alternatives fail strict pricing and the peeled-carrier interval conditions. This closes `(12,64)`.

The [h70 binder](Continuation/B/Close70.py) replays the historical primary spectrum and all four remaining primary heights. For the last exact secondary child, the anonymous carrier roles are closed by the three-target argument and the disjoint free exterior emitter role by the four-target argument; no candidate windows survive. This closes `(12,70)`. Within `(12,38)`, the [cold graft](Continuation/B/Cut38.py) excludes row 45366 from the 22-parent-prefix cover; the other 21 rows are explicitly retained. The [middle-fiber continuation](Continuation/B/MidNext.py) leaves `{1,2,4,6,8,10,12}` on the mandatory owner axis of `(12,60)`, and a separate [size certificate](Continuation/B/Mid.py) removes height 38 in `(12,52)`. Neither is an excluded whole second cell.

In `(2,6)`, the [anchor binder](Continuation/A/Frontier.py) closes anchor-2 heights 12, 24, 26 and 36. At 24 it covers both the carrier CRT and the remaining square's two exact owner axes; at 36 it binds a 40-height owner spectrum to five terminal projections. For anchor 22 it replays exact owner spectra, role pricing and two-sided CRT at heights 4, 6, 8, 10 and 12. These nine original triples are excluded in full; the other eight keep `(2,6)` open. Refinements of the unnamed interior linear Euler role for other anchor-22 heights are not whole-triple exclusions.

The [h54 initial split](Continuation/F/H54.py) and [high-height replay](Continuation/F/H54High.py) exclude three of eleven owner heights and leave `{2,4,5,6,8,9,10,12}`. In `(18,20)` the [authenticated high outputs](Continuation/C/H20High.py) and [eighth-height role census](Continuation/C/H20Eight.py) leave only the first forced owner's square. The [third axis of `(18,18)`](Continuation/C/H18Third.py) only restricts the already surviving square sub-branch. The [h66 stage](Continuation/F/H66Stage.py) leaves seventeen compulsory-owner heights; the [initial h8 axis](Continuation/C/H8.py), [Euler height-one proof](Continuation/C/H8EulerAxis.py), [square proof](Continuation/C/H8Square.py), and [proved-absence joint price](Continuation/C/H8JointSupport.py) leave only the exact primary height six in `(18,8)`. None of these refinements changes the whole second-cell count.

In the exact `(18,1)` second cell the unique Euler power is `42409^1`. The [joint T/3 price](Continuation/Lead/H1JointPrice.md) and [mandatory 5 split](Continuation/Lead/H1Ordinary5.py) leave exactly the following third-height obligations after all certified positive-height refinements of this checkpoint:

```text
v3 ∈ {0,6,12,16,18,30,36}.
```

The [height-cover checker](Continuation/Lead/H1Coverage.py) reconstructs all 236 admissible values in the frozen parent and rechecks both weights on successively disjoint complements. At `v3=0`, the [mandatory 5 cover and refinement](Continuation/E/H1Five.md) first leave 329 heights. The [exact no-three budget checks](Continuation/E/H1ZeroBudget.py) exclude 57 more and leave 272, including eight tested but not closed. This is an alternative partition from the archived least-extra-prime cover, so the two counts are not added. The separate [carrier lemma](Continuation/E/H1CarrierTail.md) bounds the T-return of any ordinary owner of the anonymous fixed block by eight without factoring the block; it does not remove an additional exact height by itself. The separate 5-split covers both entire heights 28 and 40: its first excluded even tails are 1358 and 1342; all 678 and 670 earlier even heights, respectively, fail an absent-prime, fixed-state, size or strict abundance test. The [positive-height DP binder](Continuation/E/H1PositiveVerify.py) closes the complete mandatory-five spectra at `v3=52,58,60` (137, 168, 168 values). A separate [exact child replay](Continuation/Lead/H1Factor5.py) closes all 168 at `v3=66`, with two authenticated additional factors for the appropriate `v5` children and cutoff 701. The [increment binder](Continuation/Increment.py) additionally closes `v3=48`: it exhausts the 167 compulsory-five heights using the [factorized parent cover](Continuation/E/H1Positive48.py), then applies the [joint optional-source and abundance budgets](Continuation/Lead/H1Budget48.md) to the four surviving heights. The same abundance budget closes all 169 mandatory-five heights each at `v3=42` and `46` with cutoff 1103 and minimum finite floors 2407 and 2416, as checked by the [lower-height binder](Continuation/Lead/H1BudgetHeights.py). These deductions do not close the second cell `(18,1)`.

## Offline verification

```sh
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Verify.py
```

The command above replays the archived snapshot and regenerates the original-triple set difference. `--cold-baseline` repeats parts of the inherited stock cover; the independent [historical command matrix](Continuation/D/BaselineAudit.md) documents its precise boundary and the additional price and tree checks. WSL/Linux `--cold-h48` also invokes G++/GMP for the older h48 side windows. The [archived receipt](ReplayReceipt.json) distinguishes old checks from open obligations.

For this continuation, run the same entry with `--continuation --check`. Add `--cold-archive` to re-run the entire immediately previous default snapshot within that same run. The [results](Results.json) and [local frontier](LocalFrontier.json) report different logical levels separately. An exit code of zero means the stated proof scopes were checked, not that this open shard has closed.
