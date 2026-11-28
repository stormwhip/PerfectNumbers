# PROGRESS -- (19,46) remaining firsts 6,10,12: triage + increments

Task `task-15`, owner `root3-856`, branch `overnight-frontier-2400`, no commits.
All files under `Research/AstraFinalAfternoon2400/Overnight19-46/`.

## Status: COMPLETE (triage + verified increments). No key or shard closed.

- Claimed task-15. Read `FinalNight2400/Results.json` entry (19,46), `TenNext/Proof46.md`,
  `TenNext/Alternate.md`, `Verify46.py`, `VerifyAlternate.py`, `VerifyDOne.py`, `Price46.py`,
  `Disjoint.py`, reviews `Eleven/TenReview46.md`, `Audit/AlternateReceipt.md`, `C11/README.md`.
  PR#15 named docs (`Nineteen.md`, `First19.md`, `Second19.md`, `VectorMasks.md`,
  `SquareCertification.md`, `Euler445.md`) are about the (19,222) five-prefix -- method background
  only, no direct (19,46) packet.
- Replayed `python -I -S -B Research/FinalNight2400/TenNext/Verify46.py` -> exit 0 (13 exact
  second children; q^12: 289 price-fail + 53 source-fail, 222 necessary level pairs).
- Independently reconstructed: q=sigma(19^46) prime (pinned DeepLeaves ECPP book);
  A6=2247860239402417332211 (prime, 3 mod4) | sigma(q^6); A10=4098026841288271 (prime, 3 mod4) |
  sigma(q^10); D=1252106774386973 (prime, 1 mod4) | sigma(q^6). Direct domains:
  v_A6 in 2..38 (overflow 78), v_A10 in 2..36 (overflow 76), v_D in 41 listed values (overflow
  110). Published exclusions leave v_A6 even 2..28, v_D even 2..34, v_A10 even 2..20.
- NEW exact facts (complete trial division <= 10^6): sigma(q^6) has small prime factors exactly
  43,71; sigma(q^10) exactly 23; sigma(q^12) has NO prime factor <= 10^6 (so all prime factors of
  C=sigma(q^12) exceed 10^6). Forcing is exact: sigma(q^k) odd, coprime to 19^46 q^k, divides 2N.
  43,71,23 are 3 mod 4, hence 43^2,71^2,23^2 | N.
- NEW increment: joint weighted price on P=(19^46,q^6,A6^f,D^g), weights (1,2,1,1), excludes 81 of
  the 238 even (f,g) pairs in the q^6 fiber by strict V>10^2400 (each pair re-verified). Joint
  domain 238 -> 157 pairs. Projections NOT shrunk (f=2 survives all g; g=2 survives all f).
- Obstruction map written (REPORT.md section 3): small exponents of first 6/10 need the C11
  forests or factorization of the 313-digit (resp. 588-digit) cofactors of sigma(q^6)/sigma(q^10)
  (out of scope); q^12 inside-C levels have exact inside slack 10^2..10^35 and the new roughness
  improves only the h>c subcase by <=10^6 (2 levels below 10^6, h=c subcase open); outside levels
  pass the crude 2*pi/3 mass test.
- Deliverables: certificate.json (sha256 b22f39d4b22ab28c080aacaad8ae98649840eadaec87a815ff1794dd8d3e2d47),
  stdlib verifier verify_certificate.py (exit 0, 183 s; full log verify_out.txt),
  assemble_certificate.py (fast generator from discovery JSONs), discovery scripts
  joint_price_grid.py / q12_level_dump.py + their JSON outputs, REPORT.md.
- Verifier command: `python -I -S -B -X int_max_str_digits=0 verify_certificate.py certificate.json`
  (also `--no-q12` for a fast partial run).
