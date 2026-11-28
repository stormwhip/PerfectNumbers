# PROGRESS — task-2, canonical key (7,34), residual first fibers

Worker: `root7-thirtyfour`. Branch `overnight-frontier-2400`, no commits.
All new files confined to `Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/`.

## Final state (2026-11-29 ~02:45)

**PARTIAL covering proof sealed and independently verified: 11/21 residual
first exponents strictly excluded.**

- Sealed packet `Sealed7x34v2.json.gz`, 1480696 bytes,
  **SHA-256 `aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9`**.
- Covered (both recurrences strict, equal floors):
  34→10^2477, 36→10^2455, 40→10^2411, 42→10^2406, 46→10^2473,
  52→10^2417 (head 96), 58→10^2415, 60→10^2402 (head 96),
  66→10^2440, 72→10^2551, 78→10^2682.
- Open (not claimed): `1,4,6,10,16,18,22,24,28,30`.
- `Verify.py` EXIT 0 (170.7 s, 1883 ECPP + 121 Pocklington); `Recheck.py`
  EXIT 0 (186.5 s, same floors/SHA). Logs `Work/Verifyv2.log`,
  `Work/Recheckv2.log`.
- Earlier 5-fiber packet `Sealed7x34.json.gz`,
  SHA `b3ad1d54993975ea415682cb03ff0b2b8387e64e293176b5b0f04e51afc429f4`,
  remains valid and is superseded by v2 (strict superset of fibres).
- Ledger consequence: key (7,34) **not closed**; even full closure empties
  **0 shards** because `P7_I00002`/`P7_I00003` stay open via keys
  7,4 / 7,24 / 7,6 (`OpenFrontier.json`).

## How it was built (discovery only; never used by acceptance)

- Exact residual 21 recovered from frozen evidence (not guessed):
  `1,4,6,10,16,18,22,24,28,30,34,36,40,42,46,52,58,60,66,72,78`.
- Independent domain rebuild: 78 directly live firsts of forced pivot
  `t=77192844961`, strict raw tail 217, max 108.
- Harvested 8883 -> 29140 candidate primes and 54670 ECPP subjects from
  committed sealed packets; ownership edges encode `q | sigma(z,e)` and are
  first-exponent independent, so they transfer across fibres.
- `FastForest.py` reimplements `Compose.Forest.lower()` exactly (cross-checked
  bit-identical) with incremental stripped-pool updates; `FastGrow.py`
  transplants a shared deep tree and repairs the optimal witness with candidate
  divisors and fresh partial factorisations (`FactorOracle.py`); randomised
  restarts broke the head-96 plateaus for f=52/f=60.
- `RootBank.py` peeled medium/huge compelled primes out of the residual `D`
  cofactors; `Pock.py` produced generalised Pocklington/Lucas certificates
  (F | p-1 with F^2 > p) for all primes >= 2^64 lacking committed ECPP chains;
  `Sealer.py` assembled the packet.
- Unc. leaves that could not be certified were removed and forests re-scored
  (tabled bounds are post-removal); f=18 dropped below target after removing its
  584-bit compelled prime and is left OPEN (not claimed).
- The Ochem factor bank does not contain base `77192844961` (lead-confirmed),
  so it was not needed/used for these residuals.

## History highlights

- 22:15 claim + recon; residual 21 from receipts/verifier.
- 23:12 first complete fibre f=78 (10^2408 at head 64).
- 01:08 sealed 5-fibre V1 packet (b3ad1d54...), Verify/Recheck exit 0.
- 01:50 randomized head-96 growth closed f=52/f=60; deep seeds closed
  34/36/40/42; Pocklington solved all 78 missing chains.
- 02:30 sealed V2 (11 fibres), Verify/Recheck exit 0 at 02:36/02:40.
