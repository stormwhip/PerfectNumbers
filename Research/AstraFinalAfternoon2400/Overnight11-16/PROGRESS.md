# PROGRESS — task-8 (11,16), Overnight11-16

Worker: root31-268. Branch: overnight-frontier-2400 (no switches, no commits).
Target: canonical (11,16), forced first pivot t = sigma(11^16) = 50544702849929377;
47 live first exponents, 25 accepted, 22 residual (frozen ForestCoverage).
Hard stop 06:45.

## Update 1 — 2026-11-28 22:50 +08:00

Recon: read ElevenThirteen/{ForestPacket,SecondTree,ForestCoverage,Coverage,Seal25,
Nested}.py/md, Audit/{Check11and13Forest,CheckNested11and13,Check11x16Seal25}.py,
Session20261126/PivotCheck.py, NightLowRoute/Release/ForestReplay.py,
NightSevenForest/Release/PrimeCheck.py, Root11and13ForestReceipt.md,
Root11x16{First13,Seal25}Receipt.md, FinalNight2400/Ten/Weighted.py, and the frozen
packets/forests.

Key recovery from frozen evidence:
* exact first-pivot domain: 47 live values, raw strict tail 143, 95 rejections.
* ForestCoverage accepted = 25; remaining = 22.
* Nested.md supplement (already in the repo) closes 4 of the 22: f = 10,13,25,26.
  => pre-existing residual is 18, not 22.
* Second packets present for exactly those 4; hashes match the frozen receipts.

Built discovery tooling for the read-only WSL factor bank (/home/storm/opn) and
attempted forest generation for the residual first exponents. Bank-only owner
recursion plateaus well below 10^2400 (e.g. f=60: 2150 digits, f=2: 1482); missing
factorisations of large sigma values are the blocker.

## Update 2 — 2026-11-28 23:05 +08:00

NEW RESULT: weight-two t-price (port of the audited (11,48) Price48 method, T
replaced by our pivot) closes two residual first fibers without any factorisation:

    odd order domain of t: 3,11,17,33,51,61,183,187,561,671,1037,2013,3111
    demand d = f-1; weight-two bound N >= 11^16 * t^f * t^(2d) / F
    f=52: F = .../... (only candidate 121=11^2), floor 2588 > 2400  CLOSED
    f=60: same F,                                     floor 2989 > 2400  CLOSED

Final state:
* `certificate_11x16.json` (builder `build_certificate_11x16.py`)
* `verify11x16.py` — independent stdlib-only verifier:
  `python -I -S -B -X int_max_str_digits=0 verify11x16.py --quiet` -> **exit 0,
  15541 checks** (~11 s).
* `tamper11x16.py` — 7/7 certificate mutations rejected (exit 0 as a test).
* REPORT.md with the exact residual/obstruction table.

Scope: 25 accepted + 4 nested (re-verified) + 2 new price closures = 31 of 47 first
fibers covered. Residual open 16: 1,2,4,6,8,12,16,18,22,24,28,30,36,40,42,46.
Key (11,16) and shard P11_I00005 remain OPEN. No shared files edited; no commit.

## Update 3 — 2026-11-29 00:05 +08:00  (CORRECTION after independent audit)

The independent audit of task-14 REJECTED the f=52 and f=60 closures. Reason: for
even f the Euler prime is external, so i = v_t(q+1) can be nonzero; the ported
weight-two t-price was applied in fixed-Euler form. Correct inequality:
11^16 * t^f * Q(i) * t^(2(d-i)) / F > 10^2400 with Q(i)=max(5, 2t^i-1), i=0..d,
Euler exponent split alpha=1 vs alpha>=5.

Re-derived and implemented exactly:
* f=52 (d=51): alpha=1 closes only i<=11; alpha>=5 closes all i=0..51;
  OPEN: alpha=1, i in [12,51].
* f=60 (d=59): alpha=1 closes only i<=35; alpha>=5 closes all i=0..59;
  OPEN: alpha=1, i in [36,59].
* e = v_t(sigma(q^alpha)) = i because alpha <= 3433 and (alpha+1)/2 < t.
* t-supply: sum_atoms b = f-1-i; atom price >= t^(2(f-1-i))/F.

Corrected state: NO new full-fiber closure. 29/47 covered (25 accepted + 4
nested), residual 18 = original 18 (52 and 60 are back in the open list).
Files updated: certificate_11x16.json (v2: price_closed=[], price_retraction,
price_ibranch, residual_18), verify11x16.py (A4b rewritten; 15803 checks, exit 0,
~10 s), tamper11x16.py (11/11 mutations rejected), REPORT.md (v2), RETRACTION.md.
Key (11,16) and shard P11_I00005 remain OPEN. No commit.
