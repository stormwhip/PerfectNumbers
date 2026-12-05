# P19_I00009 continuation

The target is the exact key `(19,30)` and hence the remaining actual exponent of the original divisor shard. This packet is **partial**. The [proof](../Proof.md), [local results](../Results.json) and [local open frontier](../LocalFrontier.json) distinguish whole second cells, complete original h6 triples and smaller guarded branches. The [official ledger](../../P19I00006/OpenFrontier.json) is unchanged.

## Replaying

From the repository root (standard library only, assertions enabled):

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Verify.py --continuation --check
python -I -S -B Research/P19I00009/Continuation/Tests.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/Lead/H1PriceTests.py
python -I -S -B Research/P19I00006/Ledger.py
```

The continuation entry runs each [scoped checker](Certificates.md), including the [later increment](Lead/H1PostR5.md), regenerates its exact complement rather than trusting its receipt count, and takes typed set differences. An optional `--workers 4` replays independent scopes concurrently without changing those differences. `--cold-archive` additionally runs the immediate previous default verifier. See the [baseline audit](D/BaselineAudit.md) for older batches not re-executed by this option, and the [independent increment audit](D/IncrementAudit.md) for the separately checked mathematics and replays.

## Certificate families

- [A: h6](A/README.md) — bind nine original triples in full; track separately the unnamed interior roles of other triples.
- [B: h70 and h38](B/README.md) — full overlapping-price role cover for h70 and the exact h38 prefix exclusion.
- [C: f18](C/README.md) — multi-receiver prices and exhaustive forced-owner covers.
- [Lead: fixed Euler h1](Lead/H1JointPrice.md) — exact two-target price, then complete mandatory-five splits for several residual heights.
- [E: v3=0](E/H1Five.md) and [positive v3](E/H1Positive66.md) — separate mandatory-height partitions, anonymous carrier bounds and a joint named-owner DP.
- [F: h50 and h64](F/README.md) — authenticated two-level exact owner covers, plus [h54](F/H54.md) and [h66](F/H66High.md) partial cuts.
- [Further exact bindings](Next.py) — two original h6 triples, complete `v3=42` and `46` layers, and smaller h8, h66 and no-three masks.
- [Supplementary exact partitions](Scoped.py) — four incomplete h6 original triples, the [h32/h36 owner heights](B/Probe32x36.md), [more h66 cuts](F/H66Next.md), and the [positive-three height 36 budget](Lead/H1Budget36.py).
- [Tightened partitions](Tightened.py) — [h60 at two primary heights](B/Close60V1.md), [h66 at one primary height](F/H66Middle.py), and additional exact positive-three and [no-three](E/H1ZeroExtend.py) price cuts.

- [Latest binding](Latest.py) — full `(18,20)` [composition](C/H20Whole.py), exact nested `(12,60)` and `(12,66)` complements, and further [no-three](E/H1Zero19.py) and [positive-three](Lead/H1GenericVectors.md) exclusions.
- [Fourth binding](Advance.py) — full `(18,14)` [composition](C/H14Whole.py) and [exact mandatory-owner masks](D/LowF18.md) in `(18,2)`, `(18,4)`, `(18,6)`.
- [Further whole-cell binding](Expand.py) — full `(18,18)` and `(12,54)`, plus the h60 secondary-height-8 and h6 interior-role certificates.
- [Subsequent exact refinements](Refinements.py) — whole `(18,8)`, closure of the exact `v_P=6` h6 child, and tighter h60, h66 and fixed-Euler h1 scopes. The exact current count is 34 second cells, split `1/26/7`; the eight unresolved original h6 triples are counted separately.
- [Earlier scoped binding](Progress.py) — no change to either of those totals. At `(12,44)` only free exterior and carriers `Φ13` and `Φ45` under the double square remain; at `(12,48)` 11 primary heights remain; at `(12,58)` only the primary square with secondary heights `{2,4,8}` remains. At `(18,1)` the `v3=30` case retains only `v5=6`; at `(18,10)`, `(18,12)` and `(18,16)` the primary or descendant covers narrow further. The `(18,6)` conditional double square has only the next height 4, while original h6 triples with final anchor heights 4 and 8 each retain only a primary sextic.

- [Previous binding](MidClosures.py) closes three **whole** second cells, [(12,44)](F/Close44.py), [(12,58)](B/Close58.md) and [(12,60)](B/Close60.md), and one additional [original h6 triple](A/OriginalX8Closure.py), `(2,719850697,8)`. It also closes the fixed-Euler `v3=30` sublayer, leaving `{0,6,12,16,18}` in `(18,1)`.
- [FurtherClosures](FurtherClosures.py) closes [(12,52)](B/Close52.md), [(18,10)](C/H10Whole.py) and [(18,12)](C/H12Whole.py). The [next binding](FinalNarrow.py) also closes [(12,36)](B/Close36.md) and [(12,38)](B/Close38.md). The [scoped follow-on](NarrowAgain.py) reduces additional exact owner axes without changing the whole-cell count. [SealNext](SealNext.py) closes [(12,32)](B/Close32.md) and the original [(2,719850697,30) triple](A/OriginalX30Closure.py). [CutAgain](CutAgain.py) then closes [(12,24)](B/Close24.md) and narrows the fixed-Euler `(18,1),v3=18` subaxis. [FollowOn](FollowOn.py) closes [(18,16)](C/H16Whole.py) and gives three scoped refinements. [ThinAgain](ThinAgain.py) further narrows `(18,6)` and the original x4 sextic. [ResidualCuts](ResidualCuts.py) adds typed descendant cuts in the fixed-Euler five-axis, `(18,4)`, `(12,14)`, and the x4 sextic. Neither stage removes another whole cell or original triple. [CloseMore](CloseMore.py) closes [(12,12)](B/Close12.md) and further narrows three other exact cells. There are **22** second cells (`1/17/4`) and **6** original h6 triples remaining. The [exact manifest](../LocalFrontier.json) records the narrower owner axes separately.

[ScopeCuts](ScopeCuts.py) refines local compulsory-owner axes without removing another whole cell or original triple. [FinishSix](FinishSix.py) closes `(18,6)` after replaying the last primary height; [RefineLater](RefineLater.py) adds further scoped exclusions. [Deepen](Deepen.py) adds exact scoped exclusions; [FinishPairs](FinishPairs.py) closes `(12,34)` and `(12,48)`. The resulting complement is **19** second cells (`1/15/3`) and **6** original triples.

Each certificate is stored beside the checker consuming it (or reproduced deterministically by its checker). No remote factor database or discovery program is an acceptance dependency. Floor labels are for reporting only; the decisive comparisons are exact and strict.
