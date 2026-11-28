# Local checkfacts factor-bank tool + factor dump (task-16)

Discovery-only artefact. The factorizations below come from the local Ochem/data-v1 checkfacts bank; they are **not** acceptance evidence on their own. Large labels still need in-repo Pocklington / ECPP / Pratt chains before any proof may use them, and every claim here was checked by exact integer division (`validate_dump.py`, no bank access needed).

## 1. Bank identity and location

- WSL Ubuntu, read-only bank directory `/home/storm/opn/` (owner `storm`).
- `facts.idx` = **1,322,332,128 B** = 32 bytes x **41,322,879** sorted `IdxEntry` records; `facts.dat` = **745,826,778 B** of factor text. Both sizes match `Scripts/Run72hWSL.sh` exactly.
- Built by `/home/storm/opn/build_index.cpp` from `checkfacts.txt.gz` with sha256 `ff1e84b119949ffcce57b29616d57ed5d03793ad3e4f74f1b203ad0e809f4119` (the pinned input; `build_index` and `opn_tree_v5.cpp` are present alongside). The local `facts.*` were not rebuilt here; only the query tool and dumps were produced.

## 2. Exact query protocol

`facts.idx` is a sorted array of `struct IdxEntry {uint64 h1, h2, offset; uint32 len;}` (28 bytes payload, **32-byte stride**, little endian). The key string is `"<base> <d>"` (decimal, single space). Its 128-bit key is the FNV-1a / SplitMix mix used in `build_index.cpp` and `opn_tree_v5.cpp::hash128`:

```text
a = 14695981039346656037; b = 1099511628211 ^ 0x9e3779b97f4a7c15
for byte c in key:  a = (a^c)*1099511628211 mod 2^64
                    b = ((b^c)*0xbf58476d1ce4e5b9 mod 2^64) ^ (b>>31)
```
Binary search on `(h1,h2)` (h1 first), then read `facts.dat[offset:offset+len]` and split into decimal integers. Repeated integers encode multiplicity. `bank_query.py` implements exactly this with `mmap` (stdlib only).

### What the key means (validated, and a correction to task-12)
`opn_tree_v5.cpp::get_sigma_fact(p,a)` uses key `p+" "+str(a+1)` and treats the returned integers as factors of `sigma(p^a)`. Empirically the bank stores entries only for **prime** `D = a+1`: all 28,857 keys in a 1 MB sample of the raw stream have prime `D`, and every query with a composite `D` (3 4, 3 6, 3 12, 3 9, 331 132, ...) returns empty. For prime `D`, `sigma(p^{D-1}) = Phi_D(p)`, so a bank value is a prime factor of the cyclotomic block `Phi_D(p)`. Composite-index blocks are **not** in the bank; the dump factors them by exact computation plus trial division <= 100000.

Protocol anchors (checked by `validate_dump.py`):

- key `11 19` returns exactly `[6115909044841454629]` = `sigma(11^18)`;
- the committed (11,18) f=9 forest split prime `641963186899372033350364829221389409361` is returned under key `6115909044841454629 5` and divides `Phi_5(6115909044841454629)` exactly;
- the committed (11,16) f=25 divisor `239337374873` is returned under key `50544702849929377 2` and divides `Phi_2(50544702849929377)` exactly;
- `3 3 -> [13]`, `3 13 -> [797161]` match exact cyclotomic values.

## 3. Files and commands

| file | role |
|---|---|
| `bank_query.py` | stdlib mmap query tool + `--selfcheck` |
| `bank_dump.py` | queries the bank and writes `factor_dump.json`, `raw_query_results.json` |
| `factor_dump.json` | per-fiber cyclotomic blocks, compulsory residue `D`, validated factor lists, primality labels, protocol anchors |
| `raw_query_results.json` | raw integer lists returned for every queried key |
| `validate_dump.py` | exact-integer revalidation without the bank |
| `validation_summary.json` | validator output digest/counts |
| `factor_table.md` | per-fiber summary table |
| `gen_readme.py` | regenerates this README |

```sh
# inside WSL Ubuntu
cd /mnt/e/PerfectNumbers/Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/bank
python3 bank_query.py --selfcheck
python3 bank_dump.py              # queries /home/storm/opn/facts.*
# on Windows or WSL (no bank needed):
python -I -S -B -X int_max_str_digits=0 validate_dump.py
```

## 4. Validation result

- 72 residual fibers, 91 cyclotomic blocks, 184 dumped factors re-divided exactly into `Phi_d(base)` with exact multiplicities; 74 first-level factor checks.
- `sigma(base^F)` and `D = sigma(X)/gcd(sigma(X),X)` recomputed exactly for every fiber; the dumped factor product divides `D`, and `D fully factored` is claimed only when the product equals `D` exactly.
- **14 of 72 residual fibers now have a completely factored compulsory residue D**: `11,16:f=1, 11,16:f=12, 11,16:f=2, 11,16:f=4, 11,16:f=6, 11,18:f=1, 11,18:f=10, 11,18:f=2, 11,18:f=22, 11,18:f=28, 11,18:f=4, 31,2:f=4, 31,2:f=6, 7,34:f=1`.
- 58 fibers remain partially factored (unfactored cofactor digits in the table).
- (7,34)'s base `77192844961` is **absent from the entire bank** (zero factors under every key `77192844961 *`); its small-F factors above come only from exact `Phi` computation, trial division and the committed `sigma(7^34)` factorization.

## 5. Blocked-key findings (what this unblocks)

- **(11,18)**: all 21 residual firsts have bank factors; **D fully factored for F = 1, 2, 4, 10, 22, 28** -> these six first fibers are search-ready for forest certificates. F=16 still has only one known 40-digit factor of `Phi_17(t)` (220-digit cofactor) in this local snapshot.
- **(11,16)**: all 18 residual firsts have bank factors; **D fully factored for F = 1, 2, 4, 6, 12**. (Committed `Nested.md`/`FinalReceipt.md` give 18 residual firsts; the task brief said 16.)
- **(31,2)**: 11/12 residual firsts have bank factors; **D fully factored for F = 4, 6**; the ten large-exponent residuals (130..282) keep 317-702-digit unfactored cofactors; F=192 has no bank factors at all (single 484-digit cofactor).
- **(7,34)**: the bank cannot unblock this key: base `77192844961` is absent. Only F=1 becomes fully factored (via committed A factors); the other 20 residuals keep 50-850-digit unfactored cofactors. A different factor source is required for root7-thirtyfour.

### Primality / acceptance caveat

- 72 fibers contain 319 known D factors: all factors below 2^64 were proven prime by deterministic Miller-Rabin inside the validator; larger labels are marked `large-bank-claimed`.
- 4 large labels lack an in-repo ECPP chain file under `Research/NightOrder/ECPP` and therefore need Pocklington/ECPP/Pratt certificates before any acceptance:
  - 11,18 F=52 (85 bits): `35059140541204741563445093`
  - 11,16 F=36 (68 bits): `214879512873548988131`
  - 11,16 F=42 (101 bits): `1673513756930793753053750170673`
  - 11,16 F=60 (107 bits): `86132720493227360397803962063133`
- The remaining large labels do have an in-repo ECPP chain file keyed by `sha256(decimal)[:24].json.gz`; primality acceptance still goes through that committed chain, not through this dump.
- The bank snapshot is dated ~2022/2023 (checkfacts.txt.gz 12/2022); newer public factorizations may not be present. Composite cyclotomic indices are never stored in the bank, so composite-index blocks are only trial-factored <= 100000 here.

## 6. Per-fiber table

| key | F | sigma(base^F) digits | D digits | known D factors | unfactored digits | D fully factored |
|---|---:|---:|---:|---:|---:|:---:|
| 11,18 | 1 | 19 | 19 | 5 | 0 | **yes** |
| 11,18 | 2 | 38 | 38 | 5 | 0 | **yes** |
| 11,18 | 4 | 76 | 76 | 6 | 0 | **yes** |
| 11,18 | 5 | 94 | 94 | 12 | 34 | no |
| 11,18 | 8 | 151 | 151 | 6 | 111 | no |
| 11,18 | 10 | 188 | 187 | 4 | 0 | **yes** |
| 11,18 | 12 | 226 | 226 | 6 | 87 | no |
| 11,18 | 16 | 301 | 301 | 1 | 220 | no |
| 11,18 | 17 | 320 | 320 | 15 | 252 | no |
| 11,18 | 22 | 414 | 414 | 3 | 0 | **yes** |
| 11,18 | 24 | 451 | 451 | 6 | 376 | no |
| 11,18 | 25 | 470 | 470 | 11 | 313 | no |
| 11,18 | 26 | 489 | 489 | 8 | 441 | no |
| 11,18 | 28 | 527 | 527 | 3 | 0 | **yes** |
| 11,18 | 30 | 564 | 564 | 1 | 558 | no |
| 11,18 | 33 | 620 | 620 | 8 | 514 | no |
| 11,18 | 36 | 677 | 677 | 5 | 648 | no |
| 11,18 | 40 | 752 | 752 | 1 | 744 | no |
| 11,18 | 42 | 790 | 790 | 4 | 750 | no |
| 11,18 | 46 | 865 | 865 | 1 | 861 | no |
| 11,18 | 52 | 977 | 977 | 5 | 912 | no |
| 11,16 | 1 | 17 | 17 | 4 | 0 | **yes** |
| 11,16 | 2 | 34 | 34 | 7 | 0 | **yes** |
| 11,16 | 4 | 67 | 67 | 2 | 0 | **yes** |
| 11,16 | 6 | 101 | 101 | 4 | 0 | **yes** |
| 11,16 | 8 | 134 | 134 | 8 | 97 | no |
| 11,16 | 12 | 201 | 201 | 4 | 0 | **yes** |
| 11,16 | 16 | 268 | 268 | 7 | 171 | no |
| 11,16 | 18 | 301 | 301 | 3 | 272 | no |
| 11,16 | 22 | 368 | 368 | 1 | 362 | no |
| 11,16 | 24 | 401 | 401 | 3 | 331 | no |
| 11,16 | 28 | 468 | 468 | 2 | 452 | no |
| 11,16 | 30 | 502 | 502 | 2 | 473 | no |
| 11,16 | 36 | 602 | 602 | 3 | 569 | no |
| 11,16 | 40 | 669 | 669 | 1 | 665 | no |
| 11,16 | 42 | 702 | 702 | 2 | 656 | no |
| 11,16 | 46 | 769 | 769 | 1 | 760 | no |
| 11,16 | 52 | 869 | 869 | 2 | 859 | no |
| 11,16 | 60 | 1003 | 1003 | 3 | 966 | no |
| 31,2 | 4 | 11 | 11 | 4 | 0 | **yes** |
| 31,2 | 6 | 16 | 16 | 3 | 0 | **yes** |
| 31,2 | 130 | 328 | 329 | 4 | 317 | no |
| 31,2 | 150 | 378 | 379 | 3 | 347 | no |
| 31,2 | 172 | 434 | 434 | 4 | 416 | no |
| 31,2 | 178 | 449 | 450 | 4 | 428 | no |
| 31,2 | 192 | 484 | 485 | 1 | 484 | no |
| 31,2 | 222 | 560 | 560 | 2 | 552 | no |
| 31,2 | 240 | 605 | 606 | 2 | 595 | no |
| 31,2 | 250 | 630 | 631 | 3 | 611 | no |
| 31,2 | 280 | 706 | 707 | 3 | 681 | no |
| 31,2 | 282 | 711 | 712 | 2 | 702 | no |
| 7,34 | 1 | 11 | 29 | 7 | 0 | **yes** |
| 7,34 | 4 | 44 | 62 | 5 | 43 | no |
| 7,34 | 6 | 66 | 83 | 6 | 59 | no |
| 7,34 | 10 | 109 | 127 | 5 | 108 | no |
| 7,34 | 16 | 175 | 193 | 5 | 171 | no |
| 7,34 | 18 | 196 | 214 | 4 | 196 | no |
| 7,34 | 22 | 240 | 258 | 4 | 240 | no |
| 7,34 | 24 | 262 | 280 | 6 | 258 | no |
| 7,34 | 28 | 305 | 323 | 5 | 302 | no |
| 7,34 | 30 | 327 | 345 | 5 | 323 | no |
| 7,34 | 34 | 371 | 388 | 7 | 363 | no |
| 7,34 | 36 | 392 | 410 | 7 | 381 | no |
| 7,34 | 40 | 436 | 454 | 6 | 428 | no |
| 7,34 | 42 | 458 | 476 | 6 | 449 | no |
| 7,34 | 46 | 501 | 519 | 5 | 499 | no |
| 7,34 | 52 | 567 | 585 | 5 | 565 | no |
| 7,34 | 58 | 632 | 650 | 4 | 632 | no |
| 7,34 | 60 | 654 | 672 | 4 | 654 | no |
| 7,34 | 66 | 719 | 737 | 5 | 717 | no |
| 7,34 | 72 | 784 | 802 | 4 | 784 | no |
| 7,34 | 78 | 850 | 868 | 4 | 850 | no |


## 7. Digests

```text
4e8a16e6f4cf12d1d0d2517bc2f1929d4332bd1c85252a574ffdc12d965d73b0  factor_dump.json
3f5eba200b6854d4019d2646c3357fa282437e0c2f8e6f63e1aeb0f0c4fc365f  raw_query_results.json
846f5e223db2bbfd19aa8e5e541bfa61d1a7e2916ae269046503b6b6a0a16c6e  validation_summary.json
d8336a28e11957ae5e64d3d920b93899d48f8acb849fa6c88162892cf18eef72  factor_table.md
7f1c87ccd07e7c9ec474cb96f2d5ddbdbefd7d3c691deeab3370d75af5ec1692  bank_query.py
36cbc3e8f5ed68a6323c203707a6ef28b7458601e0ab38bcf26d2097dd50b91d  bank_dump.py
5f3cf91d4642533ca234733190631b3b4f3683f0907654bb5be81e2159582fdc  validate_dump.py
```
