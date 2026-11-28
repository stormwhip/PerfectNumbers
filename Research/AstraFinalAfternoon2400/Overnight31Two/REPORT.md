# Overnight31Two — final report: exact key (31,2), task-1

**Verdict: NO-GO. Zero of the 12 residual first fibers is certified closed. No packet is
sealed. Exact key `(31,2)` and shard `P31_I00000` remain OPEN.**

Scope: odd perfect `N <= 10^2400`, canonical root `p=31`, exact `v_31(N)=2` (so `19,7,11 ∤ N`).
First split on the compulsory pivot `t=331` (`sigma(31^2)=3*331`) gives the frozen direct domain
of **143** live exact exponents, raw size tail **952**. The frozen accepted evidence covers 131;
the exact residual set is

```text
{4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282}
```

All work is confined to `Research/AstraFinalAfternoon2400/Overnight31Two/`. No shared ledger,
frontier, doc or existing script was modified. Nothing was committed.

## 1. Acceptance pipeline (built and proven this session)

The packet schema is `{e, pivot, cases, ecpp}`; node types `split` / `forest`
(`{type,roots,owners,head}`). I rebuilt, from a pinned accepted forest, a standalone packet
closing only `(31,2)` first 16 and replayed it with the two acceptance entry points:

```text
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/ThirtyOne/ForestVerify.py \
       Research/AstraFinalAfternoon2400/Overnight31Two/_test16.json.gz
  exit 0, closed=[16], open=142, ecpp=191, forest floor 2411 digits
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Audit/Check31Forest.py \
       Research/AstraFinalAfternoon2400/Overnight31Two/_test16.json.gz
  exit 0, PASS independent exact-sigma splitting and parity-capacity forest DP,
  initial count/tail (143,952), floor(log10) 2411
```

Transcripts: `Logs/verify_test16_forestverify.txt`, `Logs/verify_test16_check31.txt`.
`Seal.py` / `SealClosed.py` reproduce this sealing path for any forest (they recompute
`C.validate_forest`, `C.Forest.lower` and `PivotCheck.exact_leaf` from the frozen row).
Pocklington/Pratt rows are **not** usable: both acceptance verifiers authenticate primes
`>= 2^64` only through `PrimeCheck.level` (ECPP/AGK) chains.

## 2. Final measured bounds (both acceptance recurrences, saved owner sets)

Every number below is recomputed from the saved forest file by **both** acceptance
recurrences (`Compose.Forest` in `ForestVerify.py` and the independent parity-capacity DP of
`Audit/Check31Forest.py`); the two floors agree exactly in every row. All are strictly below
2400, so no fiber is closed.

| first | base `X*D` digits | needed gain | strict bound digits | gap | roots (all divide D) |
|---:|---:|---:|---:|---:|---|
| 4 | 23 | 2377 | 1589 | 811 | 3, 5, 37861, 63601 |
| 6 | 33 | 2367 | 2042 | 358 | 3, 2180921, 604842197 |
| 130 | 658 | 1742 | 1972 | 428 | 3, 263, 5503, 77291 |
| 150 | 759 | 1641 | 2040 | 360 | 3, 20112810879947, 2204509363082628799 |
| 172 | 870 | 1530 | **2334** | **66** | 3, 9343, 25951, 3152071073 |
| 178 | 900 | 1500 | 1796 | 604 | 3, 359, 1797877, 3972766097 |
| 222 | 1122 | 1278 | 1466 | 934 | 3, 80623421 |
| 240 | 1212 | 1188 | 1458 | 942 | 3, 30849553487 |
| 250 | 1263 | 1137 | 1850 | 550 | 3, 1489938511, 39851392489 |
| 280 | 1414 | 986 | 2128 | 272 | 3, 341895312739, 72048099209171 |
| 282 | 1424 | 976 | 2059 | 341 | 3, 1830611537 |
| 192 | 972 | 1428 | — | — | 3 only (see §4) |

Machine-readable: `ResidualTable.json` (SHA-256 `f5ab7b1d94145b465603bce424dc59553edc861e1b51e659a9e947ea296271f2`),
`Obstruction.json`. Owner-set snapshots: `Work/best_<h>.json`.

Discovery-side best values reached during the search (owner sets were not retained, therefore
**not** acceptance evidence): `172 -> 2334`, `280 -> 2237`, `6 -> 2122`, `282 -> 2069`,
`150 -> 2040`, `130 -> 1972`, `250 -> 1850`, `178 -> 1822`, `240 -> 1760`, `4 -> 1593`,
`222 -> 1466`.

## 3. Compulsory-root arithmetic (new this session)

For every residual `h`, `h+1` is prime and

```text
D(h) = 3 * Phi_{h+1}(331)   (31,331 already stripped by X)
```

so the only certifiable roots are prime factors of `D(h)`. Using direct live queries to the
Ochem factor bank (see §5):

* `h=4`, `h=6`: `D` is **completely factored** (`4: 3*5*37861*63601`;
  `6: 3*2180921*604842197`).
* `h=130,150,172,178,222,240,250,280,282`: bank supplies the small factors listed in the
  table; a 317–702-digit BPSW-composite cofactor of `Phi_{h+1}(331)` remains unfactored.
* `h=192`: the bank has **no** factor of `Phi_193(331)`; the only root is `3`.

## 4. The obstruction (exact, reproducible)

The forest lower bound is `X*D/prod(root^v) * prod(node(root,v))`, and
`node(z,h) = min` over the checked candidate exponents `f` of
`z^f * nonsupport(sigma_odd(z,f), U) * prod node(children)`, with the size tail
`z^{f_tail}` after `head` admissible candidates. `head <= 1024` is a hard verifier limit
(`Compose.validate_forest`).

1. **h = 192 is structurally impossible** with the present certified-prime supply:
   `D = 3*C` with `C` a 484-digit composite that neither the Ochem bank nor bounded ECM can
   split, so `3` is the only root. Even with the maximum permitted `head=1024`,
   `node(3,1) <= 3^{1+2*1024} ~ 10^978`, while `2400 - 972 = 1428` digits of gain are
   required. This is independent of how many ECPP chains one can generate.
2. **All other residuals are capacity-feasible but candidate-capped.** The binding witness in
   every saved forest ends on a candidate whose stripped residual cofactor is a large
   **composite with two large prime factors** (or a large composite not resolvable by the
   bank / bounded ECM), so that candidate cannot be raised any further; and because the DP
   takes the *minimum* over all `head` candidates, the node value cannot be pushed to the
   tail cap. Exact binding witnesses (node prime digits, candidate `f`, residual digits,
   residual prime?):
   * `h=4`: `(5 digits, f=60, 269, composite)`, `(106 digits, f=4, 423, composite)`;
   * `h=6`: `(7,52,328,no)`, `(9,30,253,no)`, `(12,18,182,PRIME)` but 604 bits not certifiable once deeper;
   * `h=130`: `(10,36,349,no)`, `(6,30,157,no)`;
   * `h=150`: `(14,6,79,no)`, `(19,4,48,no)`, `(9,18,160,no)`, `(16,6,81,no)`;
   * `h=172`: `(7,36,229,no)`, `(5,60,261,no)`, `(10,18,171,no)` — the 171-digit residual is
     `sigma(3152071073,18)`, a 568-bit composite with no resolvable factor;
   * `h=178`: `(11,12,110,no)`, `(7,18,113,no)`, `(10,18,173,no)`;
   * `h=222`: `(8,22,174,PRIME)` alone on the binding path — one 174-digit prime residual is
     certifiable but the 934-digit gap needs forests of certified owners that the repair loop
     cannot route onto the min path;
   * `h=240`: `(11,12,126,no)`;
   * `h=250`: `(10,12,111,no)`, `(43,4,169,no)`;
   * `h=280`: `(12,4,47,no)`, `(14,4,43,no)`, `(12,12,142,PRIME)`;
   * `h=282`: `(10,10,89,no)`, `(5,58,212,no)`, `(3,6,16,no)`.
   In addition the DP stripping pool `U = X*D*prod(owners)` is global: declaring a prime q under
   one parent removes it from every other candidate's residual, so moving the min requires a
   coordinated (non-greedy) ownership assignment; exhaustive search is infeasible in the time
   available and no complete packet was produced.
3. No analytic leaf type applies: `ForestVerify.py` accepts only `split`/`forest` plus the four
   fixed price nodes (`price6`, `joint6`, `price2_316`, `price2_400`), and the (31,2) residual
   rows match none of the pinned price scopes.

Consequently the honest statement is: **the residual 12 first fibers are not closed; exact key
`(31,2)` is not closed; shard `P31_I00000` keeps its single open key. No shard count changes.**

## 5. Assets built this session (reusable, all discovery-side)

1. **Live Ochem factor bank access.** Own C++ helper `qbank.cpp` (+`qbank`, compiled in WSL
   with g++) mmaps `/home/storm/opn/facts.idx` (1,322,332,128 B) and `facts.dat`
   (745,826,778 B), keyed by `<p> <a+1>` (factors of `sigma(p^a)` with powers of two removed)
   via the frozen 128-bit FNV/SplitMix hash. It answers the role the previous worker's
   `facts.idx` hint index filled. Confirmed block factorizations: `331 5`, `331 7`, `331 131`,
   `331 151`, `331 173`, `331 179`, `331 223`, `331 241`, `331 251`, `331 281`, `331 283`
   (all but `331 193 = MISS`).
2. **Sealed-evidence harvest.** `HarvestECPP.py` scanned every `*.json.gz`/`*.json` under
   `Research/` and collected **253,930 distinct ECPP-certified subject integers**
   (`ecpp_harvest.json`, 19–1462 digits); `HarvestForests.py` collected **248,427 preserved
   sigma-chain forests** / 647,890 primes (`forest_harvest.json`); `MakeUnion.py` reduced them
   to a 565,696-edge ownership graph and a 647,561-prime certified pool.
3. **Working ECPP (AGK) chain generator.** `EcppGen.py` implements the Atkin–Goldwasser–Kilian
   level: class-number-one CM discriminants `{-3,-4,-7,-8,-11,-12,-16,-19,-27,-28,-43,-67,-163}`,
   Cornacchia representation `4n = t^2+|D|v^2`, CM curve construction with exhaustive twist
   search, Lucas/EC point order test, and a recursive downrun with ECM-assisted partial
   splitting of `n+1-t` (`sympy.ntheory.ecm`; note the sympy-1.14 API location). Every emitted
   level is verified with the frozen `PrimeCheck.level` at generation time. Measured: random
   primes 70–300 bits in seconds (depth 1–12); 450-bit primes in ~166 s; a 142-digit
   (469-bit) residual was certified with a depth-10 chain in 460 s. Inventory:
   **104 new certified chains, subjects up to 109 digits** (`ecpp_gen.json`, SHA-256
   `fc3963d203ce1d54a08e657808b88e4aecce32b650b787729d96336b57ae0012`); each row is directly
   replayable by `ForestVerify.py`/`Check31Forest.py`. This is the missing tool that the
   earlier partial packets lacked, and it is available to other frontier workers
   (e.g. `(7,34)`).
4. **Growth machinery**: `Grow31.py` (union-graph seed + optimal-witness repair + pool
   divisibility scan), `Attach.py` (ECPP attach of prime residuals / perfect powers /
   bank factors, `MAXBITS=520`), `Targeted.py` (multi-candidate hunt with repair cycles),
   `Seal.py`/`SealClosed.py`, `FinalMeasure.py`, `Obstruct.py`.

## 6. Commands used for the final numbers

```powershell
python -I -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight31Two/FinalMeasure.py
  # exit 0; ResidualTable.json; both recurrences computed per row (see table §2)
python -I -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Overnight31Two/Obstruct.py
  # exit 0; Obstruction.json with caps and binding witnesses
# pipeline proof (sealed re-run of a known accepted forest):
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/ThirtyOne/ForestVerify.py \
       Research/AstraFinalAfternoon2400/Overnight31Two/_test16.json.gz           # exit 0
python -I -S -B -X int_max_str_digits=0 Research/AstraFinalAfternoon2400/Audit/Check31Forest.py \
       Research/AstraFinalAfternoon2400/Overnight31Two/_test16.json.gz           # exit 0
```

## 7. What would actually close (31,2)

* For the ten capacity-feasible residuals: a coordinated ownership assignment that attaches
  generated ECPP primes **recursively** on every candidate below a node's current minimum, so
  the DP minimum reaches the tail cap; measured effort already reaches 2334 (h=172, 66 short)
  and 2237 (h=280, 163 short) with only partially routed attachments. This is engineering,
  not a mathematical obstruction, and the new ECPP generator removes the prime-certification
  bottleneck for it.
* For `h=192`: a **factor** of `Phi_193(331)` (484-digit composite) is required; without any
  second compulsory root the bound is provably below `10^2400` (see §4.1).
* Alternatively a verifier-supported analytic price leaf for `(31,2)` rows would bypass the
  forest DP; none of the four pinned price node types applies.

## 8. Bottom line

* Fibers newly closed and sealed: **none**.
* Independently verified certificates produced: **none claimed** (only the pipeline-proof
  packet for the already-accepted first 16, SHA-256 `04a67d51...dada29`, both verifiers exit 0).
* `P31_I00000` remains open; exact key `(31,2)` remains open; no ledger/shard update is
  warranted from this session.
* The reusable assets (§5) are the concrete positive result: live bank, 253,930 sealed ECPP
  subjects, 248,427 preserved forests, a working ECPP generator, and exact per-residual
  obstruction data.
