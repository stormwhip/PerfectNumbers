# Part B — Ochem checkfacts factor bank: reachability, format, suitability, cost

> **UPDATE (task-16).** The full bank is already present on this machine in WSL
> Ubuntu at `/home/storm/opn/` (`facts.dat` 745,826,778 B, `facts.idx`
> 1,322,332,128 B, matching the pinned sizes). No download is needed. The query
> tool, exact protocol validation and the factor dumps for the blocked keys are
> in `bank/` (see `bank/README_bank.md`, `bank/factor_dump.json`); the
> reachability/cost analysis below is retained as the original task-12 record
> and is superseded by that local execution.

Recon only. **No huge file was downloaded.** The 666 MiB `checkfacts.txt.gz` was
never fetched; only a 1 MB byte range (plus a 7.5 MB timing probe) and the small
composite list `t1200.txt` (5,116,118 B) were downloaded. Two larger composite
lists (`t1600.txt`, `t2300.txt`) were started in the background as an optional
coverage cross-check and aborted when it became clear they were not needed;
their partial files were deleted. All recorded metadata is in this directory and
re-checked offline by `FactorBankRecon.py`:

| artefact | value |
|---|---|
| primary URL | `https://www.lirmm.fr/~ochem/opn/checkfacts.txt.gz` |
| GitHub asset | `https://github.com/stormwhip/PerfectNumbers/releases/download/data-v1/checkfacts.txt.gz` (release `data-v1`) |
| size | **698,719,834 B** = 666.6 MiB (both mirrors agree) |
| sha256 | **ff1e84b119949ffcce57b29616d57ed5d03793ad3e4f74f1b203ad0e809f4119** (GitHub asset digest = pinned value in `Scripts/Run72hWSL.sh`) |
| HTTP | `200 OK`, `Accept-Ranges: bytes`, `Last-Modified: 2025-09-20` |
| expanded index | `facts.dat` 745,826,778 B + `facts.idx` 1,322,332,128 B (32 B × 41,322,879 groups), built by `Sources/Cpp/BuildIndex.cpp` |
| license/format docs | Ochem OPN page `https://www.lirmm.fr/~ochem/opn/`, section "Known factors" |

## Reachability (measured once; no download of the bank)

* lirmm: reachable, ranged reads work. Throughput measured **≈ 41.7 kB/s**
  (7.5 MB in 180 s ranged fetch), i.e. **≈ 4.5 h** for the full 666 MiB.
* GitHub release asset: metadata and digest reachable via `gh` (Go HTTP stack);
  a 12.8 MB partial transfer ran at **≈ 21 kB/s** → **≈ 9 h**. Direct `curl` to
  `github.com` / `objects.githubusercontent.com` fails in this sandbox (TLS
  exit 35), while `gh`'s API path works.
* Consequence: the bank is *reachable* but the full download does **not fit the
  remaining session budget** (hard stop 06:45) once pipeline/index time is added.

## Format (verified from the 1 MB range sample)

`sample_1MB.gz` is a byte range of the gzip stream (single gzip member — no
random access: a gzip magic found near the tail is a false positive with invalid
header flags). Inflation of the first 1 MB yields ≈ 2.44 MB and 83,503 lines; the
first lines are

```
3 2 2
3 3 13
3 5 11
3 7 1093
3 13 797161
```

i.e. each line is `base d f1 f2 ...` where `base` is a prime, `d` the
cyclotomic index, and the listed primes divide `Φ_d(base)` (equivalently
`σ(base^(d-1))`). Groups are consecutive for equal `(base, d)` and the file is
sorted by ascending base (3 → 2309 inside the 1 MB sample). This matches
Ochem's page ("format `p q+1 f`, `f` a factor of `σ(p^q)`, all three prime") and
the repository's own reader: `Sources/Cpp/BuildIndex.cpp` groups lines by the
first two space-separated tokens, and `Research/Session20261126/Discover.py`
`Bank.get(p,n)` looks up the 128-bit hash of `f"{p} {n}"` and tests
`Φ_n(p) % f == 0` — exactly the (base, cyclotomic index) key we need.
`FactorBankRecon.py` re-verifies 4,946 prime-index groups by exact order tests
(`base^d ≡ 1 mod f`, with the `f = d` exception when `base ≡ 1 mod d`).

## Suitability for the blocked residual D-blocks

The needed objects are factorizations of `Φ_d(base)` for the compulsory bases of
the blocked keys. Three independent positive signals:

1. **The bank's own documentation uses our base.** The Ochem page's
   "Circumventing roadblocks" example is literally
   `σ(11^18) = 6115909044841454629`, `σ(6115909044841454629^16) = C301`, and it
   states that the C301 factors are now known. So `base = 6115909044841454629`
   is definitely inside Ochem's computation.
2. **Small composite lists corroborate coverage.** `t1200.txt` (the list of
   first-appearing composites while targeting `N > 10^1200`) contains
   `6115909044841454629 30 <composite>` (so `σ(t^30)` was a roadblock), and 16
   lines with base `331` whose exponents include **130, 150, 172** — exactly
   residual first exponents of `(31,2)`. `(7,34)`'s pivot `77192844961` does not
   appear in `t1200` (inconclusive, not negative).
3. **Exact first-level query lists are small.** For each residual first `f`,
   the needed lookups are `(base, d)` for `d | f+1`, `d > 1`:
   `(11,18)`: base `6115909044841454629`, 21 firsts → **21 distinct indices**;
   `(31,2)`: base `331`, 12 firsts → **12**; `(7,34)`: base `77192844961`,
   21 firsts → **21**; **54 distinct lookups total**. Found factors then become
   new bases for deeper round, exactly as in the historical discovery; a
   composite cofactor that the bank does not hold stays unresolved (that is the
   same limitation that left the current residuals open).

## Lookup design (recommended)

* Official path: build `facts.dat` + `facts.idx` with the committed
  `Sources/Cpp/BuildIndex.cpp` (zlib; needs ~3 GB free disk) and perform O(log n)
  hash lookups per `(p, d)`, then recurse. Best for a large systematic sweep.
* Lightweight path: a single streaming pass over the decompressed 666 MiB text
  (~2.4 GB inflated, 25–50 M lines) matching only the 54 target keys; no 2 GB
  index, ~5–15 min CPU after download. Best for a first availability test.
* Either way the full sha256 must be checked against
  `ff1e84b1…` before use (requires the complete 666 MiB download).

## Go / no-go

* **Suitability: GO.** Format, key convention and base coverage line up with the
  committed discovery protocol; the blocked bases demonstrably occur in Ochem's
  data.
* **Execution inside this session: NO-GO.** 666 MiB at 21–42 kB/s is 4.5–9 h of
  download plus scan/index time, beyond the 06:45 hard stop if started after
  ~02:00. Recommended next step (outside this task): authorize a background
  download (prefer lirmm ranged/segmented or a host with better throughput),
  verify sha256, run the single-pass key scan, then build the recursive forest
  inputs for the 54 first-level keys. A cheaper complement is to re-check the
  small `tXXXX.txt` lists (5–48 MB each) as coverage indicators only; they are
  snapshots of *unfactored* composites and are not a substitute for the bank.
