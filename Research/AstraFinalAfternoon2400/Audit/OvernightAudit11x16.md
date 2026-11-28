# Audit receipt — `Overnight11-16` (canonical (11,16): 25+4 first-fiber replay, 16-open map, two price closures)

- **Task:** team task-14, independent adversarial audit (auditor `auditor-one`).
- **Repository:** `E:\PerfectNumbers`, branch `overnight-frontier-2400` (not switched,
  nothing committed).  My new files are only under
  `Research/AstraFinalAfternoon2400/OvernightAudit/` and this receipt.
- **Audited deliverable:** `Research/AstraFinalAfternoon2400/Overnight11-16/`
  (`REPORT.md`, `certificate_11x16.json`, `verify11x16.py`).  The worker's discovery
  code (`discover_forests.py`, `bank_probe.py`, `price_11x16.py`, the WSL factor bank)
  was **not** read or imported as evidence.  `verify11x16.py` was read for logic review
  and run as a cross-check only.
- **Date:** 2026-11-28/29 (+08:00).
- **Certificate SHA-256:** `1e79a30fc3fa07c3a74a7e6d1324002ae5ec0b539dd18d24c7f8bb910637ab22`
  (`certificate_11x16.json`; the frozen inputs' hashes match the report table).

## VERDICT

**REJECT (as stated) — the two new price closures f = 52 and f = 60 are not
established.**  The weight-two t-price inequality that `verify11x16.py` checks is the
*fixed-Euler* special case of the audited `(11,48)` method; it silently drops the
Euler-component allocation.  For f = 52 / 60 the exact exponent of t is even, so the
Euler prime is **external** to the fixed rows and its linear factor can supply
`i = v_t(q+1)` units of t.  The correct inequality then loses a factor ~`t^i`; it still
exceeds 10^2400 only for `i <= 11` (f=52) resp. `i <= 35` (f=60), while `i` can be as
large as `d = f-1 = 51` resp. 59.  More precisely, only the case Euler exponent
`alpha = 1` with those `i` is missed (for `alpha >= 5` the Euler base `q^5` alone pays
`t^(2i)`).  Details in §5.  Consequently the honest count is **29 of 47 first fibers
covered and 18 open**, not 31 / 16.

**ACCEPT WITH SCOPE for everything else:** the first-pivot domain (47 live / tail 143 /
95 rejections), the Pratt primality of t, the independent replay of the 25 frozen
first-fiber forests and of the four nested packets (10, 13, 25, 26) with strict
>10^2400 bounds, the ECPP authentication, and the 16-element residual map and its
frozen-evidence obstruction table all check out (my scripts: 185 + 15319 + 258
independent checks, 0 failed).

## 1. Exact commands and exit statuses

From `Research/AstraFinalAfternoon2400/Overnight11-16/`:

```
python -I -S -B -X int_max_str_digits=0 verify11x16.py --quiet
    -> EXIT 0   ("RESULT: ALL CHECKS PASSED (15541 machine checks)")
python -I -S -B -X int_max_str_digits=0 tamper11x16.py
    -> EXIT 0   ("TAMPER TEST: PASS (all 7 mutations detected)")
```

Frozen prior verifiers / independent read-only re-derivations (from `ElevenThirteen/`):

```
python -I -S -B -X int_max_str_digits=0 Coverage.py            -> EXIT 0
python -I -S -B -X int_max_str_digits=0 ForestPacket.py        -> EXIT 0
    ("PASS 212 complete conditional first-pivot fibers; 92 ECPP certificates")
python -I -S -B -X int_max_str_digits=0 SecondTree.py --verify Second-11-16-10.json.gz \
  Second-11-16-13.json.gz Second-11-16-25.json.gz Second-11-16-26.json.gz \
  Second-11-18-9.json.gz Second-11-48-14.json.gz Second-11-48-24.json.gz \
  Second-11-48-26.json.gz Second-11-48-32.json.gz Second-13-6-124.json.gz \
  Second-13-6-150.json.gz                                       -> EXIT 0
    (all 11 nested packets replay; 11-16-{10,13,25,26} = (4,1,2401),(4,1,2401),
     (57,3,2400) incl. Seal25, (57,2,2400))
python -I -S -B -X int_max_str_digits=0 Audit/Check11x16Seal25.py -> EXIT 0
    ("PASS independent f25 full exact fiber: split/forest/price [3, 56, 1] ECPP 81")
```

My own audit scripts (from `OvernightAudit/`):

```
python -I -S -B -X int_max_str_digits=0 audit_11x16_a.py  -> EXIT 0 (185 checks)
python -I -S -B -X int_max_str_digits=0 audit_11x16_b.py  -> EXIT 0 (15319 checks)
python -I -S -B -X int_max_str_digits=0 audit_11x16_c.py  -> EXIT 0 (258 checks)
```

Logs: `OvernightAudit/audit_11x16_{a,b,c}_output.txt`,
`OvernightAudit/worker_11x16_{verify,tamper}_output.txt`,
`OvernightAudit/frozen_{coverage,forestpacket,secondtree,seal25_audit}_output.txt`.

## 2. What I recomputed myself (no worker code imported)

1. **Pivot.** `sigma(11^16) = 50544702849929377 = t`, `t = 1 mod 4`.  I factored
   `t-1` independently with Pollard rho + deterministic 64-bit MR:
   `t-1 = 2^5 · 3 · 11 · 17 · 61 · 7321 · 6304673` — equal to the certificate
   factorization, every factor prime.  All six Pocklington conditions
   (`w^(t-1) ≡ 1`, `gcd(w^((t-1)/p)-1, t) = 1`) hold and `t-1 > sqrt(t)`, so t is
   prime.
2. **First-pivot domain.**  Re-implemented the frozen `Coverage.domain` rule
   (forbidden 19,7; at most one odd exponent; Euler parity; no forbidden divisor of
   the sigma product; abundancy at most 2; size tail; `v_q(odd sigma part) <= exponent`)
   and enumerated: **47 live**, raw strict tail **143**, **95 rejections** in 1..142,
   and the strict adjacent size inequality
   `11^16 t^142 <= 10^2400 < 11^16 t^143`.  Live set equals the certificate's list,
   which equals the frozen `accepted ∪ remaining` lists.
3. **Residual map.**  Independently: `47 − 25 − 4 − 2 = 16` and
   `{1,2,4,6,8,12,16,18,22,24,28,30,36,40,42,46}`, equal to the certificate;
   frozen `ForestCoverage.json` residual 22 minus {10,13,25,26,52,60} = the same 16.
4. **25 frozen first-fiber forests** (`Forests.json.gz`, SHA-256 checked).  I
   transcribed the two frozen recurrences from their definitions
   (`Nov25/Compose/Compose.py` outgoing branch-aware forest, and
   `Session20261126/PivotCheck.exact_leaf` direct recurrence) into my own code,
   built my own `State`, wrote my own ECPP verifier (affine elliptic-curve
   arithmetic, independent formulas; every node >= 2^64 authenticated by the packet's
   frozen chain, smaller nodes by deterministic MR), and replayed all 25 leaves:
   structure (single-parent, acyclic, roots divide `D`, prime labels) valid; **both
   integer recurrences give > 10^2400** for all 25; minimum decimal floor = 2400;
   **45 distinct ECPP chains** used and all are packet members.  Matches the frozen
   `ForestPacket.py` replay (`11:16 pivot 50544702849929377 covered 25 of 47 ...
   minimum floor 2400`).
5. **Four nested packets** (`Second-11-16-{10,13,25,26}.json.gz`, SHA-256 checked).
   My own exact-sigma split (`lcm(X,S)`, strict monotone size tail, legality) gives
   the **exact child set at every split node** (1, 1, 3, 2 splits); my own
   parity-capacity forest DP gives > 10^2400 for every nested leaf; my own Seal25
   price recomputation (only odd order 107, primitive-root lifts depths 1..15, loss
   exceptions, exact rational bound) gives > 10^2400.  Counts match the frozen
   receipts exactly: f=10: 1 split + 4 forests; f=13: 1+4; f=25: 3+56+1 price;
   f=26: 2+57; ECPP chains used = packet chains.  Frozen `SecondTree.py --verify`
   agrees.
6. **Residual obstruction table (REPORT §4).**  Re-derived
   `D = nonsupport(sigma(11^16) sigma(t^f), 11^16 t^f)` and `X·D`, `X·D^2` for the 16
   residuals: all digit counts match the certificate (`D` 17..769 digits; max forced
   mass 1554 digits at f=46; all `X·D < 10^2400`); every listed known factor divides
   `D` and is proven prime (small by MR, large by its frozen ECPP chain); cofactor
   digit counts and complete-factorisation flags match; and — additionally — after
   removing the listed factors the remaining cofactor has **no prime factor <= 10^6**
   (my own sieve), so the "known factors" lists are complete with respect to the stated
   trial-division evidence.  For f=52/60 the report's `X·D^2 = 2623/3024` digits check
   out (`D` = 869/1003 digits); the "D cofactors are 859/998 digits" sentence is prose
   discovery data not present in the certificates and is not machine-checkable here.

## 3. What `verify11x16.py` checks (read for logic)

Load-bearing and correct: frozen-file SHA-256s; Pratt/Pocklington re-derivation;
domain reconstruction; the 25 forests through both recurrences with prime/ECPP
authentication; the nested split child sets, nested-parity DP and Seal25 price;
residual arithmetic; the obstruction-table arithmetic.  The 7-mutation tamper test is
rejected 7/7, so those checks are not vacuous.

## 4. Concerns / vacuous or non-load-bearing checks found

1. **The A4b price check is the fixed-Euler special case only (critical; see §5).**
   `verify11x16.py` A4b computes the price correction `F` and checks
   `11^16 t^f t^(2(f-1)) F_den > 10^2400 F_num`, but there is no Euler-allocation
   loop and the certificate's `price_closed_data` contains no Euler window field.
2. **`CK.check(True, ...)`** at the Seal25 nested terminal: the strict bound is an
   `assert` inside `seal25_price` (would abort with non-zero exit) but is not a graded
   check, and the number of loss exceptions is not compared to any expected value.
3. **A6 obstruction completeness is not verified.**  The verifier checks that the
   listed known factors are prime and divide `D`, and that the leftover cofactor is
   not itself a frozen certified prime; it does not verify that the list is *complete*
   against the frozen ECPP corpus / trial division (I added the <=10^6 trial-division
   completeness check in §2.6).
4. **Latent port discrepancy (no numerical effect here).**  In the large-order branch
   (`rlast < t`) `price_loss` keeps representatives with `pow(r,o,t^(j+1)) == 1`,
   the opposite of the audited `PivotPrice48.loss` (which keeps the *exact* depth
   `e = j`, `pow != 1`).  For this t the branch has no candidates and the resulting
   `F`/candidate list (`F = t^2/121^16`, only `r = 121`) agree exactly with my own
   exact-depth enumeration, so the numbers are unaffected — but the transcription is
   not faithful to the audited method.
5. Stale documentation in `verify11x16.py`: its header still says "residual list
   (18 values)" and "29 of 47 first fibers", while the run reports 16 / 31 (which
   themselves overstate the proven 18 / 29 by two, per §5).
6. The report's §4 "discovery attempts" paragraph (bank-only forest bounds) is
   discovery data, excluded from acceptance by the task and not checked.

## 5. THE DEFECT: the two new closures f = 52, 60 are not established

**Frozen method.**  The audited `(11,48)` price (`Price48.md`; `PivotPrice48.py`,
lines 49–85) has two regimes:

```
if any(h%2 for p,h in parts):          # Euler already fixed by an odd row
    return X * T^(2*demand)/F > B
for i in range(demand+1):              # Euler external: allocate i = v_t(q+1)
    Q = max(5, 2*T**i - 1)             # q >= Q
    if X * Q * T^(2*(demand-i))/F > B: # first inequality; else deeper analysis
        ...
```

For `(11,48)` the fixed rows are `11^48, t^36` — both exponents even — so the Euler is
external and the i-loop is applied (`Price48.md`: "All i=0..35 are examined").

**What the (11,16) port does.**  For f = 52 and 60 both fixed exponents (`11^16`,
`t^f`) are even, so the Euler prime q is **external** and its linear factor can supply
`i = v_t(q+1) > 0` units of t.  The worker's verifier/report apply the *fixed-Euler*
formula `11^16 t^f t^(2d)/F > B` (d = f−1) with no i allocation.

**Correct accounting.**  For an Euler component `q^alpha` (`q ≡ alpha ≡ 1 mod 4`,
alpha odd):

```
sigma(q^alpha) = (q+1) * sigma((q^2)^((alpha-1)/2))
```

so its t-supply splits into `i = v_t(q+1)` from the linear base q and `j_e` from the
even-exponent square-base atom `q^2`.  Writing d = f−1 and
`Q(i) = max(5, 2·t^i − 1) <= q`, the even-exponent atoms supply only `d − i` units, so
the correct inequality is

```
11^16 * t^f * Q(i) * t^(2(d-i)) / F  >  10^2400        (i = 0..d)
```

which is exactly the frozen method's first inequality.  I checked it exactly
(my script `audit_11x16_a.py`, section 6):

| f | claimed bound (i=0) | closes only for i | open i range |
|---:|---|---:|---:|
| 52 | floor 2588 > 2400 | **0 <= i <= 11** | **12 <= i <= 51** |
| 60 | floor 2989 > 2400 | **0 <= i <= 35** | **36 <= i <= 59** |

(`i = v_t(q+1) <= d = f−1` because the even-exponent atoms supply the remaining
`d − i >= 0` units, and `q >= 2t^i − 1` is the correct linear-factor size.)  So for
`i` in 12..51 (f=52) and 36..59 (f=60) the price argument gives no contradiction; the
claimed "entire first fiber impossible" does not follow — exactly as in `(11,48)`,
where the surviving `i` windows required the additional reciprocity / emitter /
lattice analysis (which the port does not contain).

**Refinement — which Euler configurations are actually missed.**  If the Euler
exponent is `alpha >= 5`, then `q^alpha >= (2t^i−1)^5 > t^{2i}` (machine-checked for
every i), so the Euler base alone pays the whole lost factor `t^i` and the
certificate's inequality is valid.  Likewise `i = 0` is valid.  Hence the unhandled
configurations are precisely **Euler exponent `alpha = 1` with
`i = v_t(q+1) in [12,51]` (f=52) resp. `[36,59]` (f=60)**.  In those windows the
correct lower bound (frozen method's first inequality) is below 10^2400, and the
(11,48)-style analysis needed to close them (external-emitter congruence / size
arguments) is absent from the (11,16) port.  The report's statement "so those two
entire first fibers are impossible" is therefore not established as delivered.

**Consequence.**  If the port is repaired by adding the frozen Euler-allocation loop
and by closing the surviving i-windows with the (11,48)-style analysis (or an
equivalent), the two closures could become valid; as delivered they are not.  The
honest residual is **18** first exponents
(`{1,2,4,6,8,12,16,18,22,24,28,30,36,40,42,46,52,60}`) and the covered count is
**29**, not 31 — unless and until the Euler windows are closed.

## 6. What is accepted

- The frozen **25-forest replay** and the **four nested packets** (10, 13, 25, 26):
  independently replayed with strict > 10^2400 bounds (both recurrences; parity DP;
  Seal25), exact child sets, deterministic/ECPP primality — **ACCEPT** (scope: frozen
  inputs).
- The **47-live domain, tail 143, residual map and obstruction table**: recomputed
  independently — **ACCEPT**.
- The **two new closures f = 52, 60**: **REJECT as stated** — the ported price is the
  fixed-Euler formula; the missed case is Euler exponent `alpha = 1` with
  `v_t(q+1) >= 12` (f=52) / `>= 36` (f=60), where the price bound falls below 10^2400.
  (For `alpha >= 5` or `v_t(q+1) = 0` the claimed inequality is valid.)
- Key `(11,16)` / shard `P11_I00005` remains open either way (the report is honest
  about non-closure of the key).

## 7. Bottom line

`task-14` audit: **REJECT the headline claim (two new price closures f=52, f=60 as
stated); ACCEPT WITH SCOPE the independently replayed 25+4 frozen fibers, the exact
first-pivot domain and the 18-residual obstruction map.**  The defect is precise and
repairable: port the Euler-allocation branch of `PivotPrice48.bound` instead of the
fixed-Euler shortcut.
