# PROGRESS -- root 3 (3,856) E3 alpha=1 multiplier windows

Branch `overnight-frontier-2400`, no commits. Files under `Research/AstraFinalAfternoon2400/Overnight3-856/`.

## task-5 (m=1): COMPLETE, verifier exit 0 (certificate.json, v1)
90 family-covered + 87 records (81 explicit prime divisors, 87 base-2 Fermat witnesses, 6
witness-only). All 177 Q_s = 2*3^s-1 composite.

## task-7 (m=5, 17 required): COMPLETE
- Fixed m: only candidate Euler prime at depth s is q_{m,s} = 2*m*3^s - 1; theory window
  680<=s<=856 independent of m.
- Families (exhaustive discovery enumeration of primes p<=300000, order of 3 + discrete log):
  m=5 -> 22 families, union 91 (named p=7, s≡5 mod6; confirmed NO mod-11 family for m=5).
  m=17 -> 23 families, union 134 (named p=7 s≡3 mod6; p=11 s≡0 mod5; p=5 s≡2 mod4).
- m=5: 177/177 composite (79 explicit divisors; 86 Fermat witnesses; 7 Fermat-only).
- m=17: 176/177 composite; **SURVIVOR (17,827): q = 34*3^827 - 1 PRIME** (397 digits, external),
  proved via Lucas n+1 theorem (BLS 1975 Thm 4): q+1 = 2*17*3^827 fully factored, d=5,
  per-r (p,q) = (7,11) for r=2, (1,-1) for r=3,17. Reported as open branch.
- certificate_m1_m5_m17.json (v2, 531 indices: 315 family + 215 records + 1 survivor),
  extended verify_certificate.py (stdlib-only, v1+v2), build_certificate_v2.py,
  families_{5,17}.json, scan_factors2.cpp, factors_m{5,17}_1e9.txt,
  factors_factordb_hints_m5m17.json, tamper_test.py (15/15 mutations rejected), REPORT.md.
- Commands: `python -I -S -B -X int_max_str_digits=0 verify_certificate.py
  certificate_m1_m5_m17.json` -> exit 0 (sha256 594cec00...); `python tamper_test.py` -> exit 0;
  legacy v1 certificate.json -> exit 0.
- Note: q-1 = 2(m*3^s-1) is not factored, so n-1 Pocklington is unavailable; primality uses the
  n+1 Lucas route (q+1 fully factored).

## task-7 OPTIONAL (m <= 1001): COMPLETE
- 334 multipliers (odd, gcd(m,6)=1, m<=1001); 59,118 candidates.
- Systematic family enumeration: 8,573 families, family coverage 41,230.
- Records 17,674 (9,984 explicit divisors from order-3 discrete-log scan p<=300000; 7,690
  Fermat-only). **214 genuine prime survivors** (327..412 digits), all external, each with a full
  Lucas n+1 primality proof (per-r (p,q) pairs allowed); listed exactly in the certificate and
  REPORT section 4.2. 149 of the 334 multipliers have >=1 survivor.
- certificate_m_le_1001.json (7.36 MB, sha256 66044847...), build_certificate_m_le_1001.py
  (~7 min build), verifier exit 0 in ~142 s, captured output verify_m1001_out.txt.
- Required-set consistency: among m in {1,5,17} the only survivor is (17,827), matching the
  required certificate; m=1, m=5 have none.

## Files/digests
See REPORT.md section 9. Reproduce commands are listed there.
