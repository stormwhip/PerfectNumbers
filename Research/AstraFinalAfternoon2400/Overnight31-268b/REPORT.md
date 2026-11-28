# REPORT — canonical (31,268), first fiber `v_3229 = 102`:
## exact small-high-base witness classification for the open `H >= 4` and `H = 3, 3 ∤ h+1` subdomains

Worker: `root31-268` (team task-13). Branch `overnight-frontier-2400` (not
switched; nothing committed). All new files are under
`Research/AstraFinalAfternoon2400/Overnight31-268b/`.

**Scope.** This is a *scoped classification*, not a closure. It makes the PR#15
"at most 423 small candidate high bases / 94,691 base–exponent pairs" programme a
machine-verified exact object: the candidate set `S`, each candidate's legal
exponent domain and paid cost, every (base, exponent) pair that exact integer /
rational inequalities exclude with strict `> 10^2400` bounds, and the exact
survivors. Neither the key `(31,268)` nor any shard is closed; no ledger file is
touched.

---

## 0. Result summary (exact counts)

| object | exact value |
|---|---|
| `pi(1700)` | 266 |
| primitive candidates `P` (odd primes ≤1700, excluding 7,11,19,31) | **261** |
| source primes `x ∈ P`, `x = 2 mod 3`, `gcd(F(x), 7·19)=1` | **81** |
| extra candidates `r > 1700` (unique `r | F(x)`) | **58** (the doc's 162 is only an upper bound) |
| **candidate set `S`** | **319** (the doc's 423 is only an upper bound) |
| max candidate | 2 507 473 < 10^8 |
| non-3 bases (318) legal exponent pairs | 132 796 |
| non-3 pairs strictly excluded by the paid-mass bound | **108 609** |
| non-3 survivor pairs | **24 187** (even `b`, `4 ≤ b ≤ cap_r`, `cap_r ∈ [68, 634]`) |
| base 3, `H >= 4` context: legal / strictly excluded / alive | 306 / **1** (`h=932`) / 305 |
| base 3, `H = 3, 3 ∤ h+1` context: legal / strictly excluded / alive | 205 / 0 / 205 |
| **`H >= 4` survivor (base, exponent) pairs** | **24 492** (`24 187 + 305`) |
| **`H = 3, 3 ∤ h+1` survivor exponents `h`** | **205** (45 positive-Euler `h ≤ 212`, 160 negative-class) |
| total strict pair exclusions | **108 610** |

---

## 1. Exact candidate set `S` and the filters

The PR#15 witness theorem (`SmallPivotRange.md`, `SmallHigh.md`) says: in the
frozen canonical `(31,268)` first fiber `v_3229 = 102`, every completion contains a
**non-Euler** prime `r ∈ S` with `r^4 | N`, `r ≠ 31, 3229`, and `r` outside the
anonymous blocks `A = Phi_269(31)/3229`, `C = Phi_103(3229)`.

The verifier re-derives `S` independently:

1. `P = {odd primes ≤ 1700} \ {7, 11, 19, 31}` — 261 elements. `7, 11, 19` are
   canonically absent (`19,7,11 ∤ N`); `31` is the fixed root; `2` is not an odd
   prime base.
2. `extras = { r > 1700 : r prime, r ≠ 3229, r | F(x) for some x ∈ P with
   x ≡ 2 (mod 3) and gcd(F(x), 7·19) = 1 }`. For each such `x`,
   `F(x) = x^2+x+1 < F(1700) = 2 891 701 < 1701^2`, so there is **at most one**
   prime factor `> 1700`; the verifier checks this for every `x` and that each
   extra `r` has a **unique** source `x` (58 extras, 81 admissible sources).
3. The fixed first pivot `3229` is removed from `S`.

Every filter is **necessary** (dropping a candidate could only lose exclusions),
so enlarging `S` would only weaken the result; the set is an over-approximation of
the witness. The stated upper bounds 423 / 162 are *not* trusted: the exact counts
are 319 / 58 (the difference is that most `x` produce no prime factor `> 1700`).
Machine checks: primality of all 319 candidates by complete trial division (max
2.5e6), exclusion of 7/11/19/31/3229, `r < 10^8`, and `A mod r ≠ 0`,
`C mod r ≠ 0` for every candidate (so `r` is outside `A` and `C`).

---

## 2. Paid cost, legal exponent domains, strict exclusions

**Paid-cost lemma (S3).** With the frozen prefix
`X = 31^268 · 3229^102`, `D = A·C`, one has `X·D | N`. For an ordinary high base
`r^b ∥ N` with `r` outside the support of `X·D` (all candidates are: `r < 10^8`
and `A, C` have no factor `≤ 10^8`), the total-inflow identity
`2N = ∏_{rows} sigma(row)` gives

```
LB(r,b) = D · r^b · lcm(X, sigma(r^b))  |  N ,      hence   N >= LB(r,b).
```

Here `b` is even and `b >= 4` (ordinary high, non-Euler; the witness is
non-Euler), and `sigma(r^b)` is odd. The verifier recomputes `LB` in exact
integer arithmetic (no factorisations, no data outside `A, C, X`).

**Legal exponent domain.**
* `r ≠ 3`: `b` even, `4 ≤ b ≤ bmax_size(r)`, where `bmax_size(r)` is the largest
  even `b` with `r^b < 10^2400` (necessary since `r^b | N < 10^2400`).
* `r = 3`: `h = b` even, `4 ≤ h ≤ 934`, and `h+1` not divisible by
  `5, 11, 23, 41, 53, 89` (the unconditional 3-row length bans,
  `ThirdBaseThree.md` §4). In the `H = 3, 3 ∤ h+1` subdomain additionally
  `3 ∤ h+1`. In the positive-Euler subcase of the `H=3` layer,
  `PaidSquares.md` gives `h ≤ 212`.

**Strict exclusions.** For every base the verifier finds the largest even
`b = cap(r)` with `LB(r,b) ≤ 10^2400` and checks the *strict* inequality
`LB(r, cap+2) > 10^2400`; `LB(r,b)` is strictly increasing in `b`, so **every**
legal `b > cap` is impossible. This excludes 108 609 non-3 pairs and, for base 3,
`h = 932` in the `H >= 4` context. (In the `H=3` context `h=932` is already
outside the legal domain because `3 | 933`; `LB(3,930)` has decimal floor 2399,
so the bound excludes nothing further there.)

**Candidate groups** (from the certificate; all counts recomputed by the verifier):

| group | bases | primitive | survivor pairs | max cap |
|---|---:|---:|---:|---:|
| `r = 3` | 1 | 1 | (listed separately) | — |
| `5–9` | 1 | 1 | 316 | 634 |
| `10–99` | 18 | 18 | 2 412 | 398 |
| `100–1700` | 241 | 241 | 18 730 | 220 |
| `1701–9999` | 16 | 0 | 957 | 136 |
| `10^4–10^5` | 18 | 0 | 898 | 110 |
| `10^5–2.6·10^6` | 24 | 0 | 874 | 86 |

The 58 extras are grouped by their unique **divisibility source** `x ∈ P`
(stored in the certificate as `extras[r] = [x]`); the 261 primitives have no
forced source.

---

## 3. Exact survivors and the open-subdomain map

**`H >= 4`.** The small witness `r ∈ S` may be any candidate. After the strict
paid-mass exclusions exactly **24 492** `(r, b)` pairs survive:
* `r = 3`: the 305 alive `h` values (even `4..934`, bans, all except `h=932`);
* `r ≠ 3`: for each of the 318 bases, every even `4 ≤ b ≤ cap(r)` — 24 187
  pairs in total.
Every other legal pair is impossible. These 24 492 configurations are the exact
small-witness survivors of the `H >= 4` subdomain; the rest of the structure
(the other high bases, Euler location and exponent, the anonymous blocks) remains
open. This subdomain is **not** closed.

**`H = 3, 3 ∤ h+1`.** All high ordinary bases are exactly `3, 31, 3229`, so the
witness must be `r = 3`. The legal `h` values are the 205 even `4..934` with
`h+1` coprime to `5,11,23,41,53,89` and `3 ∤ h+1`; the paid-mass bound excludes
none of them, so exactly **205** exponents survive:
* positive-Euler subcase (`h ≤ 212`, `PaidSquares.md`): **45** values, `h ≤ 210`;
* negative-Euler subcase: **160** values.
This subdomain is **not** closed.

Combined with the earlier work on `(31,268)` first fiber 102 (73/76 first
exponents plus the `H=3, 3|h+1` nine-terminal exclusion), the exact open leaf map
after this classification is:
```
first fiber v_3229 = 102
├── H >= 4:             24 492 small-witness (r,b) survivors     OPEN
└── H = 3:
    ├── 3 | h+1:        CLOSED (nine-terminal Euler=61 certificate)
    └── 3 ∤ h+1:        205 surviving h (45 positive / 160 negative)  OPEN
```
No shard/key can be projected from this classification.

---

## 4. Conditional inputs and machine verification

**Conditional inputs (declared in the certificate as S1–S4).**
* **S1** — frozen canonical structure: `(31,268)`, `v_3229 = 102`, `19,7,11 ∤ N`,
  `N < 10^2400`; `A, C` formulas and their roughness (project frozen input).
* **S2** — PR#15 witness theorem (`SmallPivotRange.md`, `SmallHigh.md`): every
  completion has a non-Euler `r ∈ S`, `r^4 | N`, `r ≠ 31,3229`, `r` outside `A,C`.
* **S3** — paid-cost / total-inflow lemma (§2): `LB(r,b) | N`.
* **S4** — 3-row length bans (`ThirdBaseThree.md` §4) and PaidSquares
  `h ≤ 212` for positive-Euler `H=3` (`PaidSquares.md`).

**Machine-verified by `verify31_268b.py` (2470 checks, exit 0):**
`pi(1700)=266`; exact `P`/extras/`S` lists and counts (including the uniqueness of
each extra's source and `|big|≤1` per `F(x)`); primality of all 319 candidates by
complete trial division; `A = Phi_269(31)/3229` (397 digits), `C` (358), `D = AC`
(755), `X = 31^268 3229^102`, `X·D > 10^1508`; every candidate outside `A,C`;
the exact `bmax_size` and paid-cost boundary `cap(r)` for all 318 non-3 bases with
strict `LB(cap) ≤ 10^2400 < LB(cap+2)`; monotonicity of `LB`; the full base-3
legal/alive/dead lists in both contexts and the strict `h=932` exclusion; all
survivor counts, group counts and the open-subdomain map.

Negative control: `tamper31_268b.py` mutates the certificate (candidate count,
a cap, base-3 dead list, totals, extras map, prefix digits) and every mutation is
rejected.

No probabilistic primality is used: all candidate bases are `≤ 2 507 473` and are
proved prime by exhaustive trial division.

---

## 5. Why this is only a classification (honest obstruction)

* For the `H >= 4` survivors the paid-mass bound is the strongest single-row
  inequality available without new structure. A second high base certainly
  exists, but combining a second row's forced mass requires overlap control:
  `LB_z ≥ D·X·9801` (or `D·X·488125` when the second base is `≥5`) does not
  safely combine with `LB_r` through an lcm, because the shared part is
  uncontrolled; using the max of the two bounds adds nothing (the first bound is
  already larger). More exclusion therefore needs the actual presence/overlap
  structure of the second high base or a joint price/capacity argument.
* For the `H = 3, 3 ∤ h+1` survivors the witness is the already-forced base `3`;
  `LB(3,930)` is just below `10^2400` and the paid-mass bound excludes nothing,
  so this leaf remains open on all 205 legal exponents.
* No explicit factorisation of `A, C` or of `sigma(r^b)` is needed or used.

---

## 6. Files, commands, environment

| file | role |
|---|---|
| `verify31_268b.py` | independent stdlib-only verifier (recomputes S, prefix, caps, legal domains, survivors) |
| `certificate_31_268b.json` | claims bundle (S, extras, caps, bmax, base-3 lists, totals, groups, map) |
| `build_certificate_31_268b.py` | discovery/packaging only (writes the bundle) |
| `tamper31_268b.py` | negative control (mutations rejected) |
| `verify_output.txt`, `tamper_output.txt` | captured outputs |

Commands (from this directory or the repo root):

```powershell
python -I -S -B -X int_max_str_digits=0 verify31_268b.py --quiet   # exit 0, 2470 checks
python tamper31_268b.py                                          # exit 0, mutations rejected
```

Environment: CPython 3.11.9, stdlib only, `-I -S -B`, no bytecode. Runtime ~1 s.
SHA-256 of the certificate and verifier are given in the final answer; the
certificate is regenerated deterministically by `build_certificate_31_268b.py`.
