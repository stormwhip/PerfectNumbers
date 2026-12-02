# (11,6): five completed first fibers

At the canonical key, let `f=v_45319(N)`. The bound is strict `N > 10^2400`, not a digit-count cutoff. Compared with the [frozen 19-value first-fiber remainder](../../Research/Key11x6/Stage2/EndgameNotes.md), the complete firsts in this packet are **18, 22, 24, 66, 172**. They are disjoint, yielding **84/98 closed**, 14 still open: `2,4,10,12,16,60,78,96,106,130,148,166,178,196`. The [frozen manifest](Manifest.json) pins the eight proof payloads consumed by the [one-shot isolated verification](VerifyManifest.py). Neither the key nor a shard is claimed closed. No cross-projection cell count is added to this subtotal. The [full offline replay](FinalCold.txt) completed successfully in 301.157 s.

## Exact `f=24` closure

The [old packet](../../Research/Key11x6/Stage2/F24Only6.json) closes six of seven exponents of the compelled prime `P=1249563624711317169570468747276672763279080661651`. Its verified SHA-256 is checked by [Verify24](Verify24.py). The exact axis is `4,6,10,12,16,18,22`, with raw tail 47. At the remaining `P^6` prefix `σ(P^6)` is divisible by 13297873 and 37343629. They join seven already carried certified roots (the leftover 274-digit composite is retained as anonymous mass, not treated as a prime). The [new seventh forest](Seventh.json) with 342 directed owners proves strict floor 2403 by two implementations. The Euler possibility is not excluded by assumption. The [compact whole packet replay](CompactReplay.txt) joins this with the six known siblings, replacing the expensive 13,950-edge `P^4` proof by a newly found [351-edge local forest](Supplement24.json), floor 2418. Its other direct leaf floors are `2403,2408,3362,2429,2402`; the auxiliary `P^22` floor is 2492. It verifies `open=[]` in 166.125 s.

The action is sensitive to the actual limiting exponent, not just the size of a potential factor. Start at fixed roots, calculate a minimizing legal witness, factor only its residual `σ(z^k)` blocks, add certified children to those parents, then **rebuild** the global support and recompute the minimum. [Search trace](Focus_any_0.json): zero-edge floor 997; after 10, 11, 12, 13 rounds respectively 2258, 2310, 2343, 2403. At rounds 11–13 the minimizing Euler root switches from 499560826558201 to 606301. The parent-group deletion that most hurts the final floor is deleting the outgoing subtree of 27935336611728311: 2403→2074 ([ablation](Compare.txt)).

**Which change crosses the threshold?** Freeze the 313-edge, floor-2343 prefix. Each of the 29 last-round edges in isolation produces at most 2360. Greedy removal from the whole group leaves six sufficient factors with exact floor 2401: child 322411222976532914376077399 at 701, 12338123580442797472571 at 101, 2400086472479351 at 2081647, 807869460075497 at 37343629, 1016089 at 6131, 156139 at 4803247. At the 313-edge minimizing witness the corresponding six source exponents are exactly 10,16,4,12,2,2 respectively; these are targeted outgoing sigma factors, not merely reusable nearby prime names. This is a sufficient subset, not a universal optimality claim. [Executable ablation](LastEdge.py), [cold result](LastEdge.txt).

| Same `P^6` obligation, different action | Measured outcome |
|---|---|
| Fixed roots, no edges | floor 997, insufficient |
| Blindly accept local small-factor-only minimizing grafts, split on support | no-3/has-3-no-5 floors 1432/1340; not exclusions |
| Grow only current witness, with outside factor hints; no support split | 13 rounds, 342 edges, strict floor 2403 |
| Split `3∤N` / `3|N` first, then directed hinted grafts | eight rounds per side; 205/219 edges; strict floors 2420/2421. In the `3|N` branch [the verifier](../../Research/Key11x6/Verify.py) proves `5∤N` by abundance. |
| Split on carried `z=34934131988998599136051` | All 18 even exponents 2..36, tail 74, verified; min floor 2403 (at 30). Small-factor-only pass without online hints had closed five at 28..36. More cells, no stronger coverage than the single forest. |

[Comparison checker](Compare.py) replays both alternative complete partitions and prints [per-cell floors](Compare.txt). These are arithmetic comparisons at the same prefix, **not** a new held-out/equal-compute study. Query answers are untrusted discovery hints: every root/divisibility account and forest is reconstructed; `-I -S -B` verification needs no network, SymPy, GP or GMP. [Discovery](Focused.py) and its [frozen cache](FactorHints.json) are not proof dependencies.

## Independent transfers

| First | Exact outer domain, raw tail | Newly decisive cells: edges, exact floor | Other cases |
|---|---|---|---|
| 18 | `{2,4,6,8,10,12,14}`, 29 | `2`: 462, 2414; `8`: 62, 2448 | `4,6,14` from old Stage2 packet; `10,12` recovered from prior working copy, floors 2402/2405 |
| 22 | `{1,4,6,9,10,12,13}`, 28 | `4`: 362, 2437; `6`: 565, 2425 | `1,9,13` exact abundance contradictions. `10,12` also rediscovered, floors 2413/2436. |

[Sealed f18](Supplement18.json), [sealed f22](Supplement22.json), [recovered f18 upper cells](Recovered18.json), [combined cold results](ExtrasCold.txt). The f18 recovered cases were extracted from the historical working packet `F18Axis0GraftPartial.json`, SHA-256 `a0ed34ce7827dd154e3e1414b52d57d62260c53cce317a39d76bcda8248f1d5e`; no external working tree is required at replay. Every newly used >64-bit prime not covered by a published bank carries an offline certificate, rather than a probable-prime test. The discovery loop imposes no proof obligation to factor an entire anonymous cofactor.

The same search closed [f66 directly](First66.json) in 33 rounds from floor 775 to 2402 with 652 owner edges. This is one unconditional first, without a support assumption or inner split ([cold check](First66Cold.txt)). For `f172` use the compelled 14-digit `18975794535223` with domain `2,4,8,10,12,14,16,18,22,24,26,28,30` and raw tail 61. The [thirteen forests](Upper172.json) all pass, minimum floor 2406; in particular the final tested small exponent 2 costs 2407. [Cold check](Upper172Cold.txt). No projections are summed.

Partial control: at `f178` a different projection onto exponent of 359 has exact size 48, raw tail 289. The [packet](Upper178.json) excludes twenty values; [cold verifier output](Upper178Cold.txt) gives the remaining 28 values literally. This is **not** a sixth whole-fiber result. Richest-root or larger-budget effects are not identifiable from this single projection.

From the repository root:

```powershell
python -I -S -B StudyDec02/F24/VerifyManifest.py   # five full firsts + partial f178
# independent optional method comparisons:
python -I -S -B StudyDec02/F24/Compare.py
python -I -S -B StudyDec02/F24/LastEdge.py
```
