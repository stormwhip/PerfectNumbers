# Independent second-reviewer audit: (7,34) v2 sealed packet

**Task `task-33`** (owner `root3-856`, branch `overnight-frontier-2400`, no commits). Audit
artifacts: `Research/AstraFinalAfternoon2400/OvernightAudit/audit7x34.py` and its run log.
This receipt: `Research/AstraFinalAfternoon2400/Audit/OvernightAudit7x34v2B.md`.

**VERDICT: VERIFIED_CONDITIONAL** -- the sealed packet's 11/21 first-fiber claim, both strict
recurrence floors, the 78-first exact domain, the covered/open partition, and all prime
authentication are independently reproduced with the reviewer's own stdlib code. Scope is
exactly the packet's: conditional on the canonical hypotheses, partial (11 of 21 residual
firsts), key (7,34) NOT closed, no shard changes.

---

## 1. Audited artifact

* `Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34v2.json.gz`
* bytes 1,480,696 (gzip); **SHA-256 `aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9`**
  (recomputed on the exact byte stream, matches the pinned value).
* Packet keys: `{key, ban, open, records, ecpp, pocklington}`; `key=[7,34]`, `ban=[19]`,
  11 records, 1883 ECPP subjects, 134 Pocklington rows.
* The worker's `Verify.py`/`Recheck.py` and all discovery/sealing code were **not imported and
  not used as evidence**; only the sealed JSON was read (its schema was inspected for format).

## 2. Hypotheses (as inherited; not strengthened)

odd perfect `N <= 10^2400`; `19 ∤ N`; canonical root `p = 7` with `v_7(N) = 34` exactly;
`sigma(7^34) = 29*2801*4733*2127431041*77192844961` exactly (so `t = 77192844961` is a compelled
pivot); sealed Euler bookkeeping (at most one odd exponent, it is `≡1 mod 4` at a `≡1 mod 4`
prime, all other exponents even; fresh residuals only credit prime factors of actual
`sigma(p^e)` emissions). These are the packet's stated conditions; the audit tests the sealed
claims under them.

## 3. What the reviewer recomputed (own code, no worker code)

`audit7x34.py` re-implements, from scratch:

1. deterministic 64-bit MR and an independent **projective ECPP level replay** (own point
   arithmetic and Hasse/projective checks) for all ECPP chains;
2. an exact **Pocklington/Lucas** checker: `F = prod q^e` from the row factors, `F | n-1`,
   `F^2 > n`, `a^(n-1) = 1 mod n`, `gcd(a^((n-1)/q) - 1, n) = 1` for every prime `q | F`, with
   recursive authentication of every `q`; **PRP-only primes are rejected** (a prime `>= 2^64`
   without an ECPP chain or a valid Pocklington row aborts the audit);
3. the exact first-valuation domain kernel (`lcm(X, odd sigma(X))`, bans, Euler parity/`1 mod 4`
   constraints, strict size tail);
4. **both strict forest recurrences** in separately written form: recurrence A
   (parity-capacity DP with joins and the one Euler coupon) and recurrence B (two-state
   product/absence DP), each evaluated independently per record.

## 4. Results

**Domain.** `sigma(7^34) = 29*2801*4733*2127431041*77192844961` recomputed by Horner sum and
factored exactly into the five listed primes; each is prime (64-bit MR; `t` is 37 bits).
Full factorization check `prod = sigma(7^34)` and each factor prime. The reconstructed direct
first-exponent domain of `t` has exactly **78** live exact firsts, strict raw size tail **217**,
maximum **108** -- matching the packet's domain claim; the residual 21 exact firsts (after the 57
prior accepted firsts) are exactly `1,4,6,10,16,18,22,24,28,30,34,36,40,42,46,52,58,60,66,72,78`.

**Covered / open partition.** Records cover exactly
`{34,36,40,42,46,52,58,60,66,72,78}` (11 firsts); the packet's open list is exactly
`{1,4,6,10,16,18,22,24,28,30}`; the two are disjoint and their union is the residual set -- **no
overlap, no omission**.

**Both recurrence floors (recomputed, integer, strictly `> 10^2400`).**

| first f | recurrence A | recurrence B | packet floor |
|---:|---:|---:|---:|
| 34 | 10^2477 | 10^2477 | 10^2477 |
| 36 | 10^2455 | 10^2455 | 10^2455 |
| 40 | 10^2411 | 10^2411 | 10^2411 |
| 42 | 10^2406 | 10^2406 | 10^2406 |
| 46 | 10^2473 | 10^2473 | 10^2473 |
| 52 | 10^2417 | 10^2417 | 10^2417 |
| 58 | 10^2415 | 10^2415 | 10^2415 |
| 60 | 10^2402 | 10^2402 | 10^2402 |
| 66 | 10^2440 | 10^2440 | 10^2440 |
| 72 | 10^2551 | 10^2551 | 10^2551 |
| 78 | 10^2682 | 10^2682 | 10^2682 |

Both recurrences are independently strict for every covered first; minimum strict floor
`10^2402` (f = 60), exactly as reported. For every record the exact prefix is
`[(7,34),(77192844961,f)]` with `bad=[19]`, and `exact_state` is viable.

**Prime authentication.** All vertices of all 11 forests were authenticated independently:
**1883 ECPP chain subjects used and 121 Pocklington rows used**, all exact (the 13 unused
Pocklington rows in the pool are not needed). No prime `>= 2^64` is accepted without an exact
chain or valid Pocklington row; no PRP-only acceptance occurred. Counts match the packet.

**No double counting / tree well-formedness.** Per record: roots and owner labels are pairwise
distinct (no prime appears twice), every vertex `>2`, outside the exact prefix and the ban set,
roots are compelled (`root | D = lcm(X, odd sigma(X))/X`), owners are non-compelled, the
owner/parent relation gives a unique-parent acyclic graph with every vertex reachable from the
roots; both recurrence evaluations are then performed on exactly this vertex set. All checks
passed for all 11 records.

**Tree descriptors.** Per-record `head` values are 64 for f = 34,36,40,42,46,58,66,72,78 and 96
for f = 52,60 (matches the packet table); roots per forest 4..9; owner edges per forest 6,869..
7,314 (77,286 total). There are **10 distinct universal trees** among the 11 records: f = 72 and
f = 78 share the identical `(roots, owners, head)` tree, which is then re-evaluated against their
different exact prefixes `[(7,34),(t,72)]` / `[(7,34),(t,78)]` (the two floors differ, 10^2551 vs
10^2682, because the recurrence uses the prefix-dependent `X`, `D` and pool). This is exactly the
packet's "universal tree re-evaluated per row" semantics and creates no double counting: each
fiber is an independent strict exclusion of its own exact prefix.

## 5. Commands and timing

```text
python -I -S -B -X int_max_str_digits=0 \
  Research/AstraFinalAfternoon2400/OvernightAudit/audit7x34.py \
  Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34v2.json.gz
-> exit 0 in 170.4 s
   11/11 per-first PASS lines: both recurrences strict, floors exactly the table above
   PASS PARTIAL (7,34): 11/21 residual firsts strictly excluded; covered set
   [34,36,40,42,46,52,58,60,66,72,78]; OPEN = [1,4,6,10,16,18,22,24,28,30];
   minimum strict floor 10^2402
   ECPP subjects used 1883, Pocklington rows used 121 (all exact, no PRP-only)
   AUDIT PASS sha256 aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9
```

## 6. Concerns / limits (do not affect the accepted scope)

* **Conditional and partial.** This certifies exactly 11 of 21 residual firsts under the stated
  canonical hypotheses; the key (7,34) remains open and no shard changes (the packet's own
  ledger statement is correct).
* **Discovery/pruning history not audited.** The packet removed uncertifiable large leaves and
  left f=18 open because its 584-bit compelled prime could not be certified in the worker's
  budget; the audit confirms only that no claimed fiber depends on removed leaves (all claimed
  vertices authenticate) and that f=18 is listed open. It does not re-run the discovery tree.
* **Euler bookkeeping** is taken from the packet's sealed semantics (single Euler coupon, parity
  constraints, multiplicity-valid residual credit); this is the standard sealed framework used
  by the accepted (7,*) packets, not a new assumption.
* The audit's ECPP replay is a fresh implementation of the same projective level format; it
  reproduces all 1883 chains with 64-bit termini, and the exact Pocklington conditions are fully
  re-checked, so no probabilistic-only primality is used.

## 7. Digests

| item | sha256 |
|---|---|
| sealed packet | `aaed0fcdc5b9b2be1f149a028caafeb7626fb2add6475a7e12ef54c5e64f86a9` |
| `OvernightAudit/audit7x34.py` | `6c071d9dc29375acdaa04d2864fde42aa752c7baeef2c27df202696867358f9b` |
| `OvernightAudit/audit7x34_run.log` | `d073bca3b9206c52a42fde5a6b9a4de3a19cb361f16da86612d3baec0a71b079` |

Corroboration only (not acceptance evidence): the worker's own `Verify.py` was replayed after
this audit and also exited 0 in 170.9 s with the same floors/OPEN set and 1883/121 auth counts
(`OvernightAudit/worker_verify7x34.log`). The acceptance evidence for this receipt is the
reviewer's independent `audit7x34.py` run above.

Audit code: `OvernightAudit/audit7x34.py` (stdlib only; own MR/ECPP/Pocklington/domain/both
recurrences). Run log: `OvernightAudit/audit7x34_run.log` (exit 0, 170.4 s).
