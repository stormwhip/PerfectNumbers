# Canonical shard `P11_I00005` closed: key `(11, 16)` ($N \le 10^{2400}$)

Base commit: `6cd4e0b6abc2b6e7df8903be3205f310df7b7ab2` (`main`, after PR #28). In [StudyDec02/OpenFrontier.json](../OpenFrontier.json), the canonical shard `P11_I00005` is a singleton shard whose **only** remaining key is `(11, 16)`. This note and its companion packets close all 13 complementary first fibers of `(11, 16)`, closing key `(11, 16)` (47/47) and canonical shard `P11_I00005` on the research frontier.

* [Master isolated verifier](VerifyKey11x16.py) · [union receipt](KeyReceipt.json) · [updated research ledger](OpenFrontier.json)

## Deduplicated accounting

All counts below are strictly deduplicated against the baseline (`6cd4e0b6abc2b6e7df8903be3205f310df7b7ab2`, `34/47` fibers of `(11, 16)`). Nested splits and sub-cells inside the 13 newly completed first fibers are **not** counted again as separate partial cells.

| Level | New vs. base | Accounting |
|---|---:|---|
| Canonical shard | **+1** | `P11_I00005` closed; research frontier `3038 → 3039 / 3072` closed (**33 open**) |
| Exact key | **+1** | `(11, 16)` closed `34 → 47/47`; distinct open keys `41 → 40`; singleton shards `28 → 27`; shard–key edges `44 → 43` |
| Complete first fibers | **+13** | `(11, 16): 1, 2, 4, 6, 8, 12, 18, 22, 28, 30, 36, 40, 42` |
| Extra partial cells outside complete fibers | **0** | No partial remainder left in `(11, 16)`; all sub-cells are subsumed inside the 13 complete fibers |

## Exact domain and baseline disjointness

Let $t = \sigma(11^{16}) = 50544702849929377$ ($t - 1 = 2^5 \cdot 3 \cdot 11 \cdot 17 \cdot 61 \cdot 7321 \cdot 6304673$) and $f = v_t(N)$. Under root `11`, the ordering excludes `7` and `19` ($I(11^{16}, 7^2) > 2$, $I(11^{16}, 19^2) > 2$; neither is $\equiv 1 \pmod 4$). The exact legal domain of $f$ has **47** values and its strict power tail starts at `143`.

* **Baseline 34/47** (verified disjoint): 25 direct forests + 4 nested fibers (`10, 13, 25, 26`) in `Research/AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json`, plus 5 PR #26 fibers in `Research/CrossKeys2400/` (`16, 46, 60` in `FiberPacket11x16.json.gz`; `24` in `Fiber24x11x16.json.gz`; `52` in `Fiber52x11x16.json.gz` / `ReplayFull52.json`).
* **Complementary 13/47 closed here**: `1, 2, 4, 6, 8, 12, 18, 22, 28, 30, 36, 40, 42`.
* **Remaining open valuations for `(11, 16)`**: **none (`[]`)**.

## Proof summary by fiber

Every split reconstructs the exact legal valuation domain and strict power tail via `Verify.children`. Every integer bound is checked strictly as $N > 10^{2400}$ before taking `floor10`. Every $>64$-bit prime in every accepting path carries a PARI ECPP chain replayed offline by **both** affine (`V.C.pc.level`) and projective (`V.PrimeCheck.level`) checkers with zero unused entries (`used == set(book)`), and every custom forest passes **two independent integer recurrences** (`V.C.Forest` and `Verify11x6.forest_lower_indep`).

* **`f = 4, 6, 8, 12, 18, 30`** ([PacketVerify.json.gz](PacketVerify.json.gz), stock `Research/CrossKeys2400/Verify.py`, 719 ECPP chains):
  * `f = 6` (486 edges, floor 2408), `f = 8` (465 edges, floor 2456), `f = 12` (392 edges, floor 2400), and `f = 30` (477 edges, floor 2404) close directly by single whole-fiber forests.
  * `f = 4` splits on the 43-digit prime `1730263451729489729947159213315224702803351` dividing $\Phi_5(t)$ (11 legal values, tail 55, min floor 2418).
  * `f = 18` splits on `103084332467729` dividing $\Phi_{19}(t)$ (30 legal values, tail 129, min floor 2406).
* **`f = 36` and `f = 42`** ([Fiber36x11x16.json.gz](Fiber36x11x16.json.gz), [Fiber42x11x16.json.gz](Fiber42x11x16.json.gz), stock `Research/CrossKeys2400/GenericPrice.py`):
  * All-order Hensel $t$-supply pricing plus finite Euler-location pricing on $t$-nonsupplier forests: `f = 36` uses 928 prime labels / 228 ECPP chains ($\alpha \ge 5$ floor 2571, $\min_{\alpha=1}$ floor 2403); `f = 42` uses 212 prime labels / 39 ECPP chains ($\alpha \ge 5$ floor 2575, $\min_{\alpha=1}$ floor 2409).
* **`f = 2`** ([Fiber2x11x16.json.gz](Fiber2x11x16.json.gz), [VerifySupport.py](VerifySupport.py), 237 ECPP chains):
  * $\sigma(t^2) = 3 \cdot 31 \cdot 37 \cdot 3529 \cdot 123127 \cdot 4416852373 \cdot 386855506153$ compels $3, 31, 37 \mid N$. Exact rational abundancy tests eliminate $5 \mid N$ unconditionally across all Euler placements: $v_5 \ge 2$ gives $I(11^{16}, 3^2, 5^2, 31^2, 37^2) > 2$; $v_5 = 1, v_3 \ge 4$ gives $I(11^{16}, 3^4, 5^1, 31^2, 37^2) > 2$; and $v_5 = 1, v_3 = 2$ compels $13 = \sigma(3^2)$ giving $I(11^{16}, 3^2, 5^1, 13^2, 31^2, 37^2) > 2$. Under `absent=(5,)`, a single 1,008-edge forest closes `f = 2` at strict floor **2415**.
* **`f = 1`** ([Fiber1x11x16.json.gz](Fiber1x11x16.json.gz), [VerifyAxis1.py](VerifyAxis1.py), 3,279 unique edges, 897 ECPP chains):
  * $t \equiv 1 \pmod 4$ occupies the unique Euler slot ($h = 1$), so all remaining primes have even exponents. From $(t+1)/2 = 23 \cdot 4591 \cdot 239337374873$, splitting on `239337374873` yields 34 legal values (tail 208). Whenever $3$ and $5$ are both ordinary, $I(11^{16}, 3^4, 5^2) > 2$ and $I(11^{16}, 3^2, 5^2, 13^2) > 2$ make them mutually exclusive (`ordinary35` / `split35`). All 34 values close at min floor **2400** strict.
* **`f = 28`** ([Fiber28x11x16.json.gz](Fiber28x11x16.json.gz), [VerifyAxisPriced.py](VerifyAxisPriced.py), 2,063 unique edges, 635 ECPP chains):
  * Exact split on `622558421755141` dividing $\Phi_{29}(t)$ yields 25 legal values (tail 99). Twenty-four values close by forests (`k = 22` via 2nd-level split on `3675448531`, 21 values, tail 86). The Euler cell `k = 1` (fixed Euler `622558421755141`, not a $t$-supplier) closes via `gp_cell` combining exact $t$-supply pricing (`d = 27`, `ord_loss = 1`) with a 1,543-node $t$-nonsupplier forest rooted at `[59, 10985083, 28336537]` (strict floor **2400**).
* **`f = 40`** ([Fiber40x11x16.json.gz](Fiber40x11x16.json.gz), [VerifyAxisPriced.py](VerifyAxisPriced.py), 3,306 unique edges, 1,810 ECPP chains):
  * Exact split on `5741` dividing $\Phi_{41}(t)$ yields 86 legal values (tail 280). Eighty-three values close by forests / `ordinary35` (`k = 66` via 2nd-level split on `3083`, 35 values, tail 160).
  * `k = 4` (1,287 nodes, roots `[5, 251, 865729299931]`, $\alpha \ge 5$ floor 2480, $\alpha = 1$ floor 2400) and `k = 2` (1,525 nodes, roots `[139, 237157]`, $\alpha \ge 5$ floor 2575, $\alpha = 1$ floor 2400) close via `gp_cell` with full finite Euler-location pricing (`d = 39`).
  * `k = 1` fixes `5741` as Euler prime, compelling $3^2 \cdot 11 \cdot 29 = (5741+1)/2$, hence banning $5$ unconditionally via $I(11^{16}, 3^2, 5^2, 29^2) > 2$. Partitioning on $(v_{29}, v_3)$: (A) $v_{29} \neq 262$ closes with a 1,980-node forest + $t^{78}$ pricing (floor 2400); (B) $v_{29} = 262, v_3 \neq 4$ closes with a 75-node forest + $t^{78}$ pricing (floor 2400); (C) $v_{29} = 262, v_3 = 4$ has zero forest and closes at floor **2417** via joint $(t, 11)$ ordinary supply pricing ($t^{78} \cdot 11^{39}$ for remaining 11-debt $16 - 1 - 2 = 13$), with exact Hensel verification covering all order-5 $11$-suppliers, LTE cases, and joint $11 \mid \operatorname{ord}_t(q)$ lifts.
* **`f = 22`** ([Fiber22x11x16.json.gz](Fiber22x11x16.json.gz), [VerifyAxisPriced.py](VerifyAxisPriced.py), 19,190 unique edges, 4,731 ECPP chains up to 395 digits):
  * Exact split on `828277` dividing $\Phi_{23}(t)$ yields 69 legal values (tail 280), combining dual-recurrence forests and nested splits with four exact pricing/parity certificates:
    * **`k = 102, k_2 = 16, k_3 = 1`** (fixed Euler `17`): the three cyclotomic cofactors $D_1 = \Phi_{23}(t)/828277$, $D_2 = \Phi_{103}(828277)/Q_{14}$, $D_3 = \Phi_{17}(Q_{14})/17$ ($Q_{14} = 69375936622427$) are pairwise coprime non-squares dividing $D$, each verified free of prime factors $\le 10^7$ on $p \equiv 1 \pmod{2r}$; since all remaining primes are ordinary (even exponents), each $D_i$ requires an additional factor $> 10^7$, giving $X D (10^7)^3 > 10^{2404}$.
    * **`k = 60`** (split on `14153`, 51 values, tail 229): `k_2 = 108, 106` close zero-forest via `single_target_full` supply pricing on `14153` ($14153 - 1 = 2^3 \cdot 29 \cdot 61$, $w_{\text{ord}} = 12, w_{\text{eul}} = 5$, explicit $\alpha \ge 5$ and $\alpha = 1$ block coprimality checks); all other 49 values close via forests/nested splits.
    * **`k = 4`** (split on $P_{21} = 117049310171900595161$, 23 values, tail 82): `k_2 = 22` closes via `two_target_forest` joint $(t, P_{21})$ supply pricing ($\gcd((t-1)_{\text{odd}}, (P_{21}-1)_{\text{odd}}) = 1$, $w_1 = 2, w_2 = 4$, zero deficits): $\alpha \ge 5$ and $\alpha = 1, l = 0$ close zero-forest at floor 2535; $\alpha = 1, l \ge 1$ closes with a 1,517-node `[4021]` $(t, P_{21})$-nonsupplier forest (strict floor 2400).
    * **`k = 1`** (fixed Euler `828277`, split on `37649`, 90 values, tail 361): all 70 values $k_2 \ge 42$ close zero-forest via `single_target_ord` on `37649` ($37649 - 1 = 2^4 \cdot 13 \cdot 181$, $w = 10$, 0 deficits, floor $\ge 2458$); `k_2 = 4, k_3 = 36` and `k_2 = 2, k_3 \in \{88, 82, 72\}` close zero-forest via `two_target_ord` on $(Q_{19}, 37649)$ and $(Q_{10}, 37649)$; remaining low values close via nested dual-recurrence forests (`k_2 = 2, k_3 = 2` uses $3 \mid \Phi_3(Q_{10})$ so `no3` is an immediate conflict and `has3_no5` bans $5$ unconditionally).

## Certificate inventory

| File | Fibers | Size (bytes) | ECPP chains | SHA-256 |
|---|---:|---:|---:|---|
| [PacketVerify.json.gz](PacketVerify.json.gz) | `4, 6, 8, 12, 18, 30` | 281,487 | 719 | `85a7fdccfaed4bf78c42666c0215daec1381e76dbb0c74bccb6832de40629754` |
| [Fiber36x11x16.json.gz](Fiber36x11x16.json.gz) | `36` | 119,761 | 228 | `a563fd79291ea77814d9dc8137d3a65742e90611aa89aca69576fcff0e4f3dbe` |
| [Fiber42x11x16.json.gz](Fiber42x11x16.json.gz) | `42` | 15,292 | 39 | `84940e6de81330e8f6c453414ac28697cb0e45911e897f36b45f0999f31be6fd` |
| [Fiber2x11x16.json.gz](Fiber2x11x16.json.gz) | `2` | 122,445 | 237 | `5b1ee710e3ee1a8ec769564e01e5cfc8b0d958b42c2866ba5c23d54ef99217f8` |
| [Fiber1x11x16.json.gz](Fiber1x11x16.json.gz) | `1` | 571,393 | 897 | `5ab79796ee08b79cad6d7804bd20edf198d7100c019d9f3c728c05a012db45af` |
| [Fiber28x11x16.json.gz](Fiber28x11x16.json.gz) | `28` | 308,164 | 635 | `0d6bf4b3dcc6a9737d51f54ccbe1b650a53127b1a05f759a6f2866e327d626e7` |
| [Fiber40x11x16.json.gz](Fiber40x11x16.json.gz) | `40` | 1,118,622 | 1,810 | `3c895d4f6bc65e3dad62164820035fb45d31d9227e20c97c9e89249791f2b257` |
| [Fiber22x11x16.json.gz](Fiber22x11x16.json.gz) | `22` | 2,640,072 | 4,731 | `b7496481e02c2b9df0bad5ff7ed07e9d79d62cb8f5de6a0cd990eb892d1252f3` |

## Offline cold replay commands (from repository root, stdlib only)

```sh
# Master isolated union replay (spawns -I -S -B subprocesses for all 8 packets + shard projection)
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x16/VerifyKey11x16.py

# Optional: also re-run PR #26 baseline ScopeDigest check
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x16/VerifyKey11x16.py --history

# Individual component replays
python -I -S -B -X int_max_str_digits=0 Research/CrossKeys2400/Verify.py --repo . StudyDec02/Key11x16/PacketVerify.json.gz
python -I -S -B -X int_max_str_digits=0 Research/CrossKeys2400/GenericPrice.py --repo . --key 11:16 --fiber 36 --packet StudyDec02/Key11x16/Fiber36x11x16.json.gz
python -I -S -B -X int_max_str_digits=0 Research/CrossKeys2400/GenericPrice.py --repo . --key 11:16 --fiber 42 --packet StudyDec02/Key11x16/Fiber42x11x16.json.gz
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x16/VerifySupport.py StudyDec02/Key11x16/Fiber2x11x16.json.gz
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x16/VerifyAxis1.py StudyDec02/Key11x16/Fiber1x11x16.json.gz
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x16/VerifyAxisPriced.py StudyDec02/Key11x16/Fiber28x11x16.json.gz
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x16/VerifyAxisPriced.py StudyDec02/Key11x16/Fiber40x11x16.json.gz
python -I -S -B -X int_max_str_digits=0 StudyDec02/Key11x16/VerifyAxisPriced.py StudyDec02/Key11x16/Fiber22x11x16.json.gz
```

## Remaining open frontier after `P11_I00005`

* Key `(11, 16)` / shard `P11_I00005`: **0 remaining valuations (`47/47` closed)**.
* Root-11 open shards remaining (2 of 3 previously open): `P11_I00001` (`(11, 4)`) and `P11_I00002` (`(11, 6)`, 14 open first fibers).
* Overall research frontier ([OpenFrontier.json](OpenFrontier.json)): **3039 / 3072 closed**, **33 open shards**, **40 distinct keys**, **27 singleton shards**, **43 shard–key edges**.
