# Benchmarks

The frozen base is `c79c37c21dc996ef141868e64eb5f110ba3c55bb`. We measure separately (1) closed input scopes, (2) replayed descendant obligations, and (3) roadblock candidate-set size. The second count is not a comparable number of excluded integers: two strategies may partition a domain differently. No performance claim rests on node count or a rounded floor.

## Bounded search ablation

Nine identical exact seeds: `(7,12)` cells `42-2-38.h1`, `42-2-8.h166`, `42-2-6.h166`; `(11,4):f228`; `(13,4):f156`; `(3,6):B2-150`; `(3,12):A`; `(31,268):f102`; `(19,46):q10.f2.h10`. See the pinned scopes in the [frontier adapter](Frontier.py). These frozen runs predate the opt-in block, propagation, adaptation and joint flags, which are off by default. All runs had up to 8000 nodes, 18 levels, 3 seconds per query, trial 1000, road cap 10000, and the same local small factor-hint file and replayed q46 ECPP registry. Each query was single-threaded, two independent queries at a time, WSL2 GCC/GMP, priority `nice -n 10` or `12`. GNU time reports per-process CPU rounded to hundredths and peak RSS; replay column sums per-query wall, not additional search CPU.

| Mode | Proved input scopes | Search CPU (s) | Nodes | Open leaves | Max RSS (KiB) | Certificates (bytes total) | Python replay (s wall sum) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Factor chain only | 0/9 | 0.78 | 24,181 | 5,307 | 5,240 | 134,458 | 2.50 |
| Rational recursive road | 0/9 | 1.69 | 48,178 | 10,794 | 5,248 | 286,450 | 4.64 |
| Road + zero-edge price | 0/9 | 2.38 | 48,112 | 10,655 | 5,492 | 288,480 | 4.74 |
| Road + forest | 0/9 | 3.01 | 48,088 | 10,584 | 5,512 | 307,497 | 3.49 |
| Road + fractional knapsack | 0/9 | 1.84 | 48,178 | 10,618 | 12,880 | 286,835 | 5.28 |
| Road + valuation supply | 0/9 | 1.54 | 48,178 | 10,795 | 5,240 | 286,454 | 4.30 |
| All of the above | 0/9 | 4.28 | 48,089 | 10,339 | 13,384 | 298,674 | 4.03 |

All trees were accepted as *incomplete* by the independent verifier. The all-mode trees include 152 `price`, 96 `forest`, five `knapsack`, and 68 `supply` nodes. The first two are terminal exclusions, the latter can be first-present splits. Hint-hit counts are discovery divisibility hits, not validated prunes. Aggregating independent incumbent trees does not prove any additional projection.

To repeat, first build the executable as in the [readme](Readme.md) and prepare the [legacy data](LegacyData.py) and q46 registry. Then in WSL or Linux:

```sh
python3 -I -S -B Research/ProofTreeV22/LegacyData.py .v22-local/legacy
for m in baseline basic price forest knapsack supply all; do
  nice -n 10 python3 -I -S -B Research/ProofTreeV22/Run.py \
    --engine .v22-local/ProofTreeV22 --output ".v22-local/bench-$m" --mode "$m" \
    --nodes 8000 --seconds 3 --depth 18 --workers 2 \
    --hints .v22-local/legacy/common-hints.txt --registry .v22-local/q46.json \
    7x12.new7.42-2-38.h1 7x12.new7.42-2-8.h166 7x12.new7.42-2-6.h166 \
    11x4.f228 13x4.f156 3x6.B2-150 3x12.A 31x268.f102 19x46.q10.f2.h10
done
```

## V21 diagnostic comparator

The [adapter](LegacyProbe.cpp) calls the original V21 search on the same exact seed. Initialization computes its exact prefix; descendant selection and arithmetic are unchanged. It disables the nonportable 256-mask prefix LP dataset and uses the same small local hint corpus, indexed for the seed rows, plus V21's original deterministic primorial builder. It uses the same 3-second wall limit but cannot honor V22's node or depth limits; V21 counts component branches, V22 counts preorder nodes. This is not the full historical V21 database configuration. V21 does not write replayable proof objects; its raw closed status is never added to the proved count.

| Seed | V21 diagnostic | V21 CPU / branch nodes where available | V22 all, independently replayed |
|---|---|---|---|
| `(7,12):42-2-38.h1` | Open | 0.52 s / 1,466 | Open, 5,680 closed descendant leaves |
| `(7,12):42-2-8.h166` | Legacy closed, unverified | 0.03 s | Open at uniform settings; closed under staged trial settings |
| `(7,12):42-2-6.h166` | Legacy closed, unverified | 0.04 s | Open at uniform settings; closed under staged trial settings |
| `(11,4):f228`, `(31,268):f102`, `(19,46):q10.f2.h10` | 3 s timeout each | — | Open for each |
| `(13,4):f156`, `(3,6):B2-150`, `(3,12):A` | Open | 0.24, 0.24, 0.14 s | Open for each |

Use `--legacy .v22-local/legacy` on the above `all` run. These data do **not** show a verified speedup relative to full V21.

## Certified roadblock candidate reductions

[CompareRoad](CompareRoad.py) rebuilds the exact seed, computes the complement directly, verifies its strict inequality, and replays every resulting **open** child in first-present order. At trial 20,000 and finite knapsack limit 5,000:

| State | Count cutoff / candidates | Directed knapsack cutoff / candidates |
|---|---:|---:|
| [Ochem–Rao Figure 1](https://www.lirmm.fr/~ochem/opn/), `127^192`, `B=10^1500` | 218 / 45 | 30 / 9 |
| Canonical `(31,268)`, `3229^102` exact, `B=10^2400` | 280 / 54 | 38 / 7 |

These independently certified counts do not reproduce the attachment's `45→7` and `53→4` under identical premises; V22 uses a narrower certified trial horizon and does not remove the ordinary item for the selected Euler proxy. These are strong reductions of a certified candidate set, not claims that either state is excluded. No fairness claim compares these numbers against V21's floating cutoff as if both were independently verified.

### Joint abundance–valuation cutoff

On the genuine open `3x12.A` seed, [JointComparison](JointComparison.py) rebuilds the same state and places explicit `open` nodes for every forced candidate. At finite horizon 10,000, trial 1,000 gives **288 → 205 → 139 → 117** candidates (count, knapsack, positive joint, signed exact joint); trial 20,000 gives **128 → 50 → 49 → 42**. A positive valuation multiplier is not necessary for the first two joint improvements; the anonymous and incremental-mass accounting already adds leverage. With the displayed signed witnesses, setting `eta=0` at the same mass weights makes the inequality fail. The test suite also includes a joint-only small control. No input scope is closed by these numbers.

### Euler return (range census)

The [Euler-return utility](EulerReturn.py) rederives conditional bounds for a vacant Euler slot. On the exterior location `q∤D`, it gives `q^α<10^822` under `(31,268), v_3229=102` and `<10^914` under `3x12.C`. At named `q=29` (respectively `5`), 152 (451) naked affordable exponents fall to 92 (241) after ban/capacity checks and 47 (121) after the full exact returned divisor. The other Euler locations have separate internal bounds. This census is diagnostic, not a new historical removal or whole-domain proof.

## Actual exclusions beyond the bounded ablation

The `(7,12)` exact cells `42-2-8.h166`, `42-2-6.h166`, and `42-2-2.h166` were in the frozen 711-cell newly expanded residual table. Staged higher trial limits and stronger cuts closed all three. The first admits a 32-node / 471-byte proof including a real shared forest; without forest a 36-node proof closes the same cell after trial 20,000. The second has a 480-node proof: its last leaf fixes Euler `17` and has an anonymous nonsquare residual, with `⌊B/(XD)⌋=129241`. Trial through 200,000 proves its least odd-multiplicity factor exceeds that budget. The third has a 2,088-node proof; five residual leaves close via coprime cyclotomic blocks and the final one via exact root pricing at 3500201 (ordinary exponent 2 overfills the fixed `13^1`, exponent 4 emits the banned 5, exponent ≥6 already overspends the size budget). The subsequent near-tail sweep closed `42-2-2.h162` in a 20-node proof after rechecking a harvested candidate forest. The four proof objects replayed in about 0.01, 0.52, 3.91, and 0.01 seconds in the latest WSL run.

### Joint cyclotomic target pricing at `h156`

On the three `(7,12)` seeds `42-2-{8,6,2}.h156`, the earlier bounded scan left 149, 60, and 50 open leaves respectively. A separate exact mathematical rule now closes **each whole conditional cell at the root**: two valuation obligations, at `30103` and `16148168401`, share the same row mass via CRT over lifted exact order classes. An independently derived Euler adjustment covers all possible `a=1` locations. All three use a 45-byte one-node proof; cold replay was about 3.4 seconds per seed. A matched follow-up used one worker, the same three seeds, a 3-second search budget per seed, and V22 node/depth caps 16,000/18 for both V22 variants. V22 `all` without cyclotomic joint pricing: **0/3**, 2.76 search CPU seconds, 5.44 replay CPU seconds, 441,271 certificate bytes. Adding `--joint-cyclo`: **3/3**, 1.85 search CPU seconds, 13.33 replay CPU seconds, 135 certificate bytes. Peak engine RSS was 5,536 vs 5,548 KiB. The V21 diagnostic completed all three searches OPEN in 0.83 CPU seconds total at about 78,572 KiB peak; it honors the same wall limit but not the V22 node/depth caps and emits no independently replayable proofs. The joint rule therefore improves verified coverage on this packet, not the wall time of an already successful V21 proof.

The same method closed 42 additional neighboring scopes across multiple distinct parent prefixes. The older four packet results stay independently listed: the verified residual projection is **711→662**. The new bound was found by directed arithmetic, not by the nine-query ablation or by replaying closed historical rows.

### Complete first fibers across two keys

The single-target `cyclo-return` bound takes a different Euler credit: a divisible block and its complement must both satisfy the return congruence, not merely allow a large Euler prime. This gives **12 complete first fibers** in `(11,4)` and **10** in `(13,4)`, before the later rebate variant, including `(11,4), v_3221=310` and `(13,4), v_30941=238`. The two highest illustrated roots also passed a separate brute-force modular-order discovery probe at ratio `2/1`. Their independently verified certificate scopes cover the entire fixed-valuation first fiber, including all Euler cases. These are independent of the seven-root cells; none closes a parent, key, or shard. The finite rebate variant closes another **9** and **4** respectively, and the quota DP closes two more in `(11,4)`, so the pinned lists have 110 and 69 remaining. One short complete replay can exercise both vacant and occupied Euler slots. **Deduplication:** all 37 are already independently published in the later [Unified Evening scope table](../UnifiedEvening2400/Matrix/EulerOdd/Net.json). Thus the 110 and 69 counts above are only projections against the pinned earlier first-fiber snapshot, not current historical totals. V22 adds 37 alternate machine-checkable proofs, **zero newly excluded first fibers** for this packet. The finite-loss antecedent is [BatchAudit](../UnifiedEvening2400/F/BatchAudit.py#L27-L51). See [Results](Results.json), [overlap reconciliation](Overlap.py), and [replay](Recheck.py).

### Cross-key search at `(19,46), v_q=10`

Ranked the live 905-cell q10 table by exact headroom `B/(XD)`. A two-worker run on its 24 smallest cases, with per-query 16,000 nodes / depth 17 / 4 search seconds, closed **five** exact cells: `(f,h)=(10,312),(10,310),(10,306),(10,302),(16,232)`. The trees have 27, 39, 12,608, 2,195, and 74 nodes, respectively; every epoch was independently replayed, including a pinned offline ECPP proof for `q=σ(19^46)`. The earlier q10 grid is now **905→900** under this disjoint increment (separate from the `(7,12)` count). No fiber or `(f,*)` row is closed. The other 19 initial probes remained open. Checked resume later closed the `f=10` cells `h=290,282` by replacing exactly 103 and 136 independently validated open leaves. A separate generic LTE price at target `23` closes **36** all-Euler cells (23 under `f=2`, nine under `f=4`, four under `f=10`), with four overlapping the earlier recursive results. Joint LTE at exact targets `23` and `4098026841288271` with weights 8 and 2 closes nine all-Euler cells, two already closed by the resume packet. A bounded follow-up over larger weights verifies four more cells, for **50** distinct exclusions and **855** remaining on the pinned q10 grid. No open Euler-slice-only result or duplicate root receives full-cell credit.

A later head-to-head test on `f2.h300` and `f4.h290` finds `lte-reserve 23 9 9` **2/2** versus original `lte-supply 23 9 1` **0/2** (same scope and weight; not broad autotuning). Ordinary LTE at weight 10 also proves `f4.h290`; on `f2.h300` the ordinary sweep at weights 6–16 refused. Both reserve certificates are 28-byte one-node trees; automatic and explicit C++ modes regenerate them at 0.01–0.03 search CPU seconds each, with 1.41–1.54 CPU seconds each for isolated Python replay including prime registry load. Two other omitted live cells `f2.h304/h302` close under ordinary LTE, so are not credited to reserve. The scaled nonlinear extension eliminates one more genuine cell `f4.h288` for which this base reserve finds an affordable relaxed root. Exact affine-box counting then closes four internal-linear bottlenecks (`f16.h228/h226/h222/h218`): 42,430–56,191 boxes, 3,163–3,846 terminal trial divisions, and 2.98–4.72 Python CPU seconds per root. A weighted affine follow-up closes four more `f=12` cells (`h256/h250/h248/h246`). The affine rule still finds an exterior linear possibility on `f2.h298`; the stronger exact returned-cofactor bound closes it independently. A separate parity cap on exterior Euler then closes `f2.h294` without trial candidates. A bounded follow-up using the same `23 9 9` parity witness closes six more `f=10/12` cells. An additional two-worker engine batch automatically closes **17/52** live q10 roots ranked by exact headroom (all one-node parity witnesses): 109.33 search CPU s, 153.47 summed replay wall s, 3,594,184 bytes, 13,988 KiB max engine RSS. The separate 44-root `(7,12)` queue at the same nominal per-query budget closes **0/44** (127.79 search CPU s, 109.62 summed replay wall s, 4,037,232 bytes, 17,760 KiB max RSS). These are different populations, not a head-to-head speed comparison. Exact prime-power refinement and roughness close `f2.h292`, `h290`, `h288`, and `h286`. At `h286` two verified factors of the shared residual (`23831303707`, `13080437184181`) supply the stronger parity bound; `h282/h280/h278` remain open at the same weights. A subsequent 25-root automatic split batch proves `f10.h236/h234` at the root and leaves the other 23 open. A separate stdlib [lattice replay](Lattice212.py) then closes `f16.h212` entirely despite the affine work cap and after ordinary search still left 101 open leaves. It verifies 733 exact integer-row groups in 74 windows plus 24 direct probes, using a 1,261,597-byte gzip receipt, in about 2 CPU s. LLL was discovery only, and this receipt cannot be regenerated by the C++ engine. The pinned q10 projection now has **95** new exclusions and **810** remaining.

A paired resume test starts from the same previously verified `q10:f16.h208` partial tree (99 open leaves; all 16 standalone LTE slots used). Both variants selected the same 24 tightest states, with 2 s / 1,150 nodes per child, depth 18, trial 20,000, and 30 s soft queue cap. The control skipped 24 cap-conflicting splices (search phase 6.08 wall s). The opted-in LTE fallback accepted 24 after independent checking (6.54 s search, 6.62 s final replay; 99→80 open leaves). Initial replay was 6.5 s each. This is improved reuse and branch progress, **not** a new cell exclusion. In a one-worker matched 3 s / 16,000 node / depth 18 replay on `f2.h298`, `f2.h294`, `f2.h292`, with identical ECPP discovery/verification information and witness `(23,9,9)`, affine/return/parity prove **0/3, 1/3, 2/3**. Search totals: **2.26/1.30/0.67 CPU s**; independent verification: **4.91/4.30/4.27 CPU s**; output: **322,941/208,195/104,036 bytes**, counting replayable OPEN outputs as well. Max engine RSS: **5,692/5,836/5,764 KiB**. The `h292` control stays open; these are directed ablations, not a global rate.

High-Euler follow-up on `3x6.B2-102.q193.a253` and `q229.a241`, same 3 s / one worker: V22 independently proved 2/2 in two one-node trees (96 bytes, each search under GNU time's 0.01 s resolution, ~1.1 ms combined Python replay, 5,252 KiB peak). The certified registry supplied two already proved large factor candidates, which the engine checked against actual σ. V21 diagnostic without those large candidates reported one heuristic closure and one open, ~0.61 CPU s / 81,028 KiB peak. This is not a same-information speed comparison: the V21 index does not support these large hint values. Neither legacy marker is independent evidence.

The exact fixed-Euler `3x12.B` root remains open. At horizon 10,000 and trial 20,000 the count/knapsack/signed Fermat partitions have 122/48/42 candidates. [RoadB](RoadB.py) replays a 22-child ordered partition using signed `v_3` with a checked weight-two `398581` bank; 1093 is the only rebate base and occurs in the explicit menu, not in the omitted tail. [RoadBChildren](RoadBChildren.py) then closes six full least-present children `89,97,101,103,107,109`, including all exponents on those primes. The 20,000 finite menu and an exact reduced-gain tail census (one retained base) preserve the mandatory child's signed maximum and enforce inherited bans on every retained sender. The other 16 children and the parent remain open. The GMP `--road-reduced-three 89` uses that stronger arithmetic to generate only those 16 children in ascending least-present preorder; a 17-node cap emits a strictly covering OPEN tree. The one-node terminal takes 0.07–0.08 search CPU s on least-present 89 and 109; least 83 remains OPEN. The Python batch checker recomputes the full six-scope evidence separately.

Cross-key reserve transfer, same two `(7,12)` scopes `42-2-28.h78`, `42-2-46.h70`, same single worker / 3 s / 16,000 nodes / depth 20 and all settings except reserve: control **0/2**, 5.96 search CPU s, 4.51 replay CPU s, 200,877 bytes, 13,904 KiB peak RSS; plus `--lte-reserve` **2/2**, 0.07 search CPU s, 0.31 replay CPU s, 68 bytes, 6,276 KiB peak. Both full cells were open in the pinned table. A second scan with scaled nonlinear pricing proved `42-2-30.h82` as well, and a subsequent weighted scan proved `42-2-46.h66` and `42-2-30.h80` at `w=12,f=9`. Refined coprime parity then closes `42-2-28.h72` and `42-2-30.h78`. Tuned weights add `42-2-28.h70`, `42-2-30.h74`, and `42-2-46.h62` at the same rough horizon. That takes the seven-root count to **59**, with **652** of the pinned 711 cells remaining.

Matched q10 follow-up, same single worker, trial setting, seeds `f4.h294`, `f10.h276`, `f12.h270`, and search budgets (3 s per seed, 16,000 nodes, depth 18): base `all` gives **0/3**, 2.05 search CPU seconds, 4.75 independent replay CPU seconds, 333,336 certificate bytes; `all --joint-lte` gives **3/3**, 0.28 search CPU seconds, 2.23 replay CPU seconds, 129 bytes. Peak engine RSS fell from 13,436 to 5,740 KiB. This measures the marginal effect of the rule on this selected packet, not expected global speedup.
