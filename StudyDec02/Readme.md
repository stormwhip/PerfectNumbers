# December 2 research packets (N ≤ 10^2400)

- [`(11,6)` / `P11_I00002` candidate and audit](Key11x6/Audit.md) — not accepted; the key and shard remain open.
- [`(11,16)` / `P11_I00005` evidence](Key11x16/Proof.md) · [current mainline research ledger](Key11x16/OpenFrontier.json).

## Historical snapshot: `P11_I00006` closed

Base `adbccdcd623613113c469da8b53f91bcd21f213a`, the merge of PR #26. The [research ledger](../Research/GeminiMorning2400/OpenFrontier.json) assigns this shard **only** `(11,18)`. This is not a proof that the whole frontier is closed. [Isolated union verifier](VerifyKey.py) · [union receipt](KeyReceipt.json) · [machine-readable research remainder](OpenFrontier.json).

| Level | New compared with base | Accounting |
|---|---:|---|
| Canonical shard | **1** | `P11_I00006`; 3037 → 3038 of 3072, **34 open** |
| Exact key | **1** | `(11,18)`, 33 → **37/37**; remaining distinct keys 42 → 41 |
| Complete first fibers | **9** | `(11,18):1,2,8,30`; `(11,6):18,22,24,66,172` (79 → **84/98**) |
| Additional deep cells outside those firsts | **20** | `(11,6):178`, on the exact 359-axis; 28/48 remain. The many descendants inside the nine complete fibers are not added again. |

## The four complementary `(11,18)` firsts

Put `t=6115909044841454629=σ(11^18)`; `f=v_t(N)`. Root 11 excludes 19 and 7. The bounded domain contains 37 values and its strict power tail begins at 127. The old 15 forests + nested `f=9` + PR #26's 17 firsts are disjoint. The [base proof](../Research/CrossKeys2400/Proof.md) gives their evidence. No open checkpoint is accepted merely by matching its label.

* **f=1**: `t` occupies the unique Euler slot. Both 5 and 31 divide `(t+1)/2`. If 3 occurs, the product of the abundancies at `3²,5²,11²,31²` is already >2. Hence 3 is absent. Split at `p=278218153`: the raw tail is 279, 69 exponents survive the original exact-state test, 23 conflict with the proved ban, and all 46 others pass two integer forest recurrences. Minimum floor 2400, with the strict inequality checked *before* taking the floor. [Certificate](Low/Axis1.json.gz) · [replay](Low/Axis1Receipt.json).
* **f=2**: 3 and 79 are compelled. With 5 present, abundancy leaves only `v3=4,v5=1`: handle `v3=2` using forced 13, `v3≥6` even with 5¹, and `v3=4,v5≥2` separately. The exact Euler exception implies many further individually proven small-prime bans (test each rational product); no-5 and has-5 give floors 2405 and 2488. [Verifier](Low/Support.py) · [packet](Low/Whole2.json.gz) · [receipt](Low/Whole2Receipt.json).
* **f=8**: the full factorisation of `σ(t^8)` exposes further roots. A 375-edge forest, grown after transferring only reachable eligible edges from the low firsts, covers **the whole fiber**, floor 2429, 66 ECPP subjects. No need to repeat-count the old 21/23 or the new alternative split leaf. [Packet](Low/Whole8.json.gz) · [receipt](Low/Receipt.json). The same receipt also checks 15+6 early deeper leaves at f=1,2, now entirely subsumed.
* **f=30**: `z=3349427` has 32 exact second values, raw tail 194. Replayed base coverage leaves `4,6,22,24,46,60`. The [direct forests](Low/Axis30.json.gz) cover `4,24,46`; the [recursive packet](Main18/Packet.json.gz) covers `6,24,60` and **79/81** legal exponents of 461 at `22`. Count `24` only once. [Recursive proof and tails](Main18/Proof.md). The two remaining values `2,162` are not extrapolated from siblings:
  * At `2` place the Euler prime either inside or outside the forest. Outside, both ordinary recurrences on 874 edges give strict floor **2400**. Inside, `α=1` and `z∤(e+1)` at every eligible Euler location makes all 21 units of z-debt ordinary (floor 4567). Higher Euler orders are already impossible over the entire second value 22 (floor 2500). [Packet](Low/Exterior.json.gz) · [check](Low/Exterior.py) · [receipt](Low/ExteriorReceipt.json).
  * At `162` use the same higher-order exclusion. For `α=1` set `i,j` to the capped valuations of `e+1` at `t,z`. Exact ordinary pricing charges `t^{2(29-i)} z^{28(21-j)}`. The three compulsory blocks have 558, 141 and 432 digits. If `e` divides a block `b` and `e ≡ −1 mod m`, its complementary divisor is `−b mod m`; compare the product of the two least possible sizes against `b`. Failing that test is **not** an exclusion. Eight windows remain; there add the capped depth at 461 and separately price its 161 units. For a source of order `o=5,23,115`, lifting accounts separately for `461 | (a+1)/o`; the excess exponent pays for the LTE unit. Order one is treated by LTE alone. Independent lower bounds are combined by **max**, not multiplied. Minimum linear floor **2429**. [Verifier](Low/Price162.py) · [receipt](Low/Price162Receipt.json).

The bound `3^5099>10^2400` caps every atom exponent. For the large targets `t,z>5099` there is no LTE contribution from the exponent plus one. For ordinary emitters, finite odd orders and all Hensel lifts / mixed CRT residues under the price cutoff are tested; a Fermat failure only discards a composite. All price and abundance decisions use integers or rational numbers. ECPP or deterministic bounded primality is required in the accepting forest paths; the model, PARI, discovery-time probable primes and online factor hints are never a premise. The [negative C141 factor search](Factor22/Readme.md) was useful for route selection; its new roughness bound is **not needed** to close the shard.

## Decision experiment and next work

[Grouped protocol and all A–D results](Decision/Results.md). Historical training/validation was separated by key from the 16 open targets, including held-out `(19,46):v_q=10,12`; frozen base outcomes were not inflated by the later proof campaign. The pilot exhausted its restricted pool, so addressed operation ranking rather than long-horizon throughput. All four found **zero** new exclusions within equal caps. D used 39.5% less CPU than A but left four worse gaps; no same-proof speedup. On the separate, strong **post hoc** f24 restart, shared hints made deterministic batched grafts decisive; A/B/C took the same three steps, D stopped too early. We did not deploy learned stopping in production. The proof campaign is not an equal-budget ML win.

For the next key `(11,6)` / `P11_I00002`, 14 firsts remain: `2,4,10,12,16,60,78,96,106,130,148,166,178,196`. At `178` the [saved 359-axis](F24/Upper178.json) gives 20 certified forests and [28 exact remaining values](F24/Manifest.json); try its smallest remaining value `4`, reconstruct the minimum forest witness, introduce its factored outgoing divisor sum and reprice *all* siblings. The [f24 ablation](F24/Proof.md) explains why six jointly chosen edges, not the largest individual factor, crossed the threshold. `(19,46)` retains its distinct open firsts 10,12. No new certificate was assigned to it.

## Reproduce from repository root (unoptimized Python, stdlib only for proof)

```sh
python -I -S -B StudyDec02/VerifyKey.py           # all four new firsts, incl. old partial packets, and singleton-shard join
python -I -S -B StudyDec02/VerifyKey.py --history # also PR26 complete-packet union (slow)
python -I -S -B StudyDec02/F24/VerifyManifest.py # five firsts plus 20 deep cells; frozen eight-file manifest
python -I -S -B StudyDec02/Low/Replay.py          # optional independent early low-axis packet
python -I -B StudyDec02/Decision/Summarize.py     # check experimental groups / counts
```

`VerifyKey.py` relies on the baseline ledger for already accepted firsts; `--history` repeats the PR #26 component verifiers. For the original 15+1 run `Research/AstraFinalAfternoon2400/Audit/Check11and13Forest.py` and `Research/AstraFinalAfternoon2400/Audit/CheckNested11and13.py` with `python -I -S -B -X int_max_str_digits=0`. The checker launches separate, isolated processes; CLI failures, incomplete AND nodes or equality at the cap do not count. [Learning study at PR #26](../Research/Dec02Frontier2400/LearningStudy.md) is historical evidence only. This packet updates the **research projection**, not the legacy formal records by fiat.
