# (11,18) — Overnight11-18 report: exact residual domain, verified packets, obstruction

**Status: PARTIAL / blocked by missing discovery-and-factorization evidence (not
by generic resistance). No exact key `(11,18)` or shard `P11_I00006` is closed.**

Task: task-11. Domain: odd perfect `N <= B = 10^2400`, canonical root `11`
(`19,7 ∤ N`), `v_11(N)=18`. All new files are under
`Research/AstraFinalAfternoon2400/Overnight11-18/`; no shared file or ledger was
edited and nothing was committed.

## 1. Exact remaining domain (independently reconstructed)

`sigma(11^18) = t = 6115909044841454629` (prime, `= 1 mod 4`). The exact
first-pivot domain is `37` live exponents `f = v_t(N)` with raw strict tail
`127` (`Coverage.domain`), matching the frozen `ForestCoverage.json`.

Of these, `16` first exponents are already accepted as complete conditional
fibers:

* **15 first forests** (`Forests.json.gz`, `ForestPacket.py`, independently
  audited by `Audit/Check11and13Forest.py`):
  `14, 21, 29, 32, 38, 44, 45, 49, 50, 53, 54, 57, 58, 60, 61`;
* **1 nested first** `f = 9` (`Second-11-18-9.json.gz`): one exhaustive split,
  11 strict forest leaves, all bounds `> B`; already in the frozen Astra ledger
  (`11-18-9-nested-first`) and independently replayed and re-certified by
  `Audit/CheckNested11and13.py` (`nested 1, strict forests 11, ECPP 20,
  floor 2400`).

The current residual set is therefore **21** first exponents (the task brief's
"22" is the older `ForestCoverage` state before the nested first 9):

> **1, 2, 4, 5, 8, 10, 12, 16, 17, 22, 24, 25, 26, 28, 30, 33, 36, 40, 42, 46, 52**

`Nested.md` states exactly this list. This is the exact remaining domain for
shard `P11_I00006`.

## 2. What is machine-verified (exit 0, 18 s)

Command (from repo root): `python -I -S -B -X int_max_str_digits=0
Research/AstraFinalAfternoon2400/Overnight11-18/Verify.py` → **exit 0**
(also cold-replayed from the repository root; writes `Certificate.json`).

1. **`Reconstruct.py`** — `sigma(11^18)=t` prime; 37 live firsts / tail 127;
   the 15 frozen forests re-verified with **both** frozen recurrences
   (`Compose.Forest` and `PivotCheck.exact_leaf`) and their ECPP labels; the
   nested `f=9` packet re-walked (split base, all live children, 11 forest
   leaves, strict `>B`) with its ECPP book fully used; residual `21`.
2. **`EvidenceAudit.py`** — 19 support files present (`+17801` ECPP chains);
   `ProbeForest.py` (the discovery driver), the `TrialForest-*-None-*.json`
   source packets and the external `/home/storm/opn` factor bank are **not in
   the repository and were never committed** (checked over all git objects);
   frozen ledger has exactly 16 accepted `(11,18)` fibers; the only `(11,18)`
   nested packet is `f=9` (SHA-256 `176c08f4…`); no committed packet covers any
   residual.
3. **`Obstruction.py`** — the residual bounds and the obstruction record (below).
4. **`ReplayPackets.py`** — replayed the committed verifiers: `Coverage.py`,
   `ForestPacket.py` (`PASS 212 complete conditional first-pivot fibers; 92
   ECPP certificates`), `Check11and13Forest.py` (`PASS independent domain +
   arithmetic; distinct ECPP 92 conditional fibers 212 SHA256 141fa902…`),
   `CheckNested11and13.py` (`(11,18)` first 9 PASS), and
   `SecondTree.py --verify Second-11-18-9.json.gz` (`PASS (11, 1, 2400)`).

## 3. Per-residual bounds (exact; all fail to reach `B`)

`X D | N` is the mandatory divisor for an exact prefix with stripped
compulsory remainder `D`; the empty forest gives exactly `X D` (verified
identity). Every residual has `X D < 10^1986 < 10^2400`, so a nonempty forest is
required. Trial division of `D` up to `10^6` supplies some prime roots (proved
primes below `2^64`); their rigorous roots-only bounds are far below `B`:

| f | X·D digits | gain needed (digits) | small roots of D | best local bound |
|---:|---:|---:|---|---:|
| 1 | 56 | 2344 | 5, 31 | 10^61 |
| 2 | 93 | 2307 | 3, 79, 17881 | 10^112 |
| 4 | 169 | 2231 | 101, 6221, 13421 | 10^190 |
| 5 | 206 | 2194 | 3, 5, 13, 31, 79, 2473, 17881 | 10^261 |
| 8 | 319 | 2081 | 3², 79, 109, 17881 | 10^346 |
| 10 | 393 | 2007 | 23 | 10^402 |
| 12 | 469 | 1931 | 53, 157, 313 | 10^485 |
| 16 | 619 | 1781 | (none ≤10^6) | 10^619 |
| 17 | 657 | 1743 | 3², 5, 13, 31, 79, 109, 181, 307, 2473, 17881 | 10^735 |
| 22 | 845 | 1555 | 47, 1381 | 10^853 |
| 24 | 920 | 1480 | 101, 6221, 13421, 199601 | 10^957 |
| 25 | 957 | 1443 | 5, 31, 53, 157, 313 | 10^988 |
| 26 | 995 | 1405 | 3³, 79, 109, 541, 16903, 17881 | 10^1050 |
| 28 | 1070 | 1330 | 66643 | 10^1085 |
| 30 | 1145 | 1255 | (none ≤10^6) | 10^1145 |
| 33 | 1258 | 1142 | 5, 31, 137, 42773 | 10^1291 |
| 36 | 1371 | 1029 | 37, 149, 86137, 208459 | 10^1417 |
| 40 | 1521 | 879 | (none ≤10^6) | 10^1521 |
| 42 | 1596 | 804 | 4817 | 10^1599 |
| 46 | 1747 | 653 | 2351 | 10^1757 |
| 52 | 1972 | 428 | 107 | 10^1986 |

## 4. Obstruction: evidence/tooling, not generic resistance

* The empty-forest identity `bound = X·D` is exact; all 21 residuals have
  `X·D < 10^1986 < 10^2400`, so closure needs a **nonempty** forest with the
  gain listed above.
* A stronger forest leaf requires actual prime divisors of the residual
  compulsory blocks `D` (the 18.8·f-digit cyclotomic outputs, up to ~975
  digits) plus recursively factored `sigma` blocks. **No such factorization is
  contained in the committed evidence**: `Forests.json.gz` contains only the
  15 accepted first forests, `Second-11-18-9.json.gz` only `f=9`, and no other
  committed artifact holds forest or factor data for these residuals.
* The discovery pipeline is not in the repository: `ProbeForest.py` (imported
  by `SecondTree.discover`) and its `TrialForest-*` source packets were never
  committed, and `README.md` states the read-only factor bank is external and
  discovery-only. New packets cannot be built and verified from committed
  evidence alone.
* This is **not** a "no forest DP can exceed `B`" obstruction: the accepted
  forests achieved gains up to `10^1879` (f=14: `X·D=10^544` → floor
  `10^2423`) and bound floors up to `10^3395`; 14 of the 21 residuals need
  strictly less than `10^1879` (f=52 needs only `10^428`). Mathematically the
  residuals are plausibly closable; the blocker is the missing factorization /
  discovery data.

**Conclusion:** recoverable closed fibers `16/37`; exact remaining `21`; a full
closure would need the residual `D`-block factorizations (or committed forest
packets) as input. Under the triage rule this is reported and stopped.

## 5. Files

| file | role |
|---|---|
| `Reconstruct.py` | first domain, frozen forest/nested packet re-verification, residual bounds |
| `EvidenceAudit.py` | support-file and missing-discovery audit, ledger/packet inventory |
| `Obstruction.py` | residual table, empty-forest identity, not-generically-resistant record |
| `ReplayPackets.py` | replay of `Coverage`, `ForestPacket`, `Check11and13Forest`, `CheckNested11and13`, `SecondTree` |
| `Verify.py` | single entry point; writes `Certificate.json` |

Reproduce: `cd Research/AstraFinalAfternoon2400/Overnight11-18` and run
`python -I -S -B -X int_max_str_digits=0 Verify.py` (exit 0).
