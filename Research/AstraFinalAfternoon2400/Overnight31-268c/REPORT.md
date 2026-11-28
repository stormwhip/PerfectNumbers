# REPORT — canonical (31,268), first fiber `v_3229 = 102`:
## second high ordinary base: rigorous overlap analysis, certified obstruction, and exact conditional refinements

Worker: `root31-268` (team task-17). Branch `overnight-frontier-2400` (not
switched; nothing committed). All new files are under
`Research/AstraFinalAfternoon2400/Overnight31-268c/`.

**Scope.** This continues task-13 (exact 319-candidate / 108,610-pair exclusion
object) and attempts to charge a *second* high ordinary base on top of the
survivor sets: `H >= 4` (24,492 survivor `(r,b)` pairs) and `H = 3, 3 ∤ h+1`
(205 survivor `h` values). Result:

* **no unconditional new exclusion** follows from the second high base;
* the exact overlap obstruction is proved and certified (§1);
* fixing the status of 3 gives **exact conditional refinements** (§2):
  `e3 >= 4` removes 46 pairs (survivors 24,446), `e3 = 2` removes 51 pairs
  (survivors 24,136), `e3 = 0` leaves 24,492; `H = 3, 3 ∤ h+1` stays 205.
* no key, shard or subdomain is closed; no closure claim.

---

## 1. Safe two-row divisor and the obstruction

Throughout: `X = 31^268 · 3229^102`, `A = Phi_269(31)/3229`,
`C = Phi_103(3229)`, `D = A·C`, `X·D | N`, `gcd(X,D) = 1`, `X·D > 10^1508`.
The witness `r^b ∥ N` is a non-Euler high ordinary base, `r ∈ S`, `b` even
`>= 4`; `LB(r,b) = D·r^b·lcm(X, sigma(r^b)) | N` (task-13, lemma S3).

**O1 — safe two-row divisor.** For a second high ordinary base `z^(b')`
(`z` prime, `z ∉ {r, 31, 3229, 7, 11, 19}`, `b'` even `>= 4`) one has

```
X · D · lcm( r^b·sigma(r^b),  z^(b')·sigma(z^(b')) )  |  N .
```

*Proof (prime-exponent check).* Write `L` for the lcm. For every prime `p`:
`p ∉ {r,z,31,3229,3}`: `v_p(N) = v_p(D)+v_p(sigma31)+v_p(sigma3229)+
v_p(sigma(r^b))+v_p(sigma(z^(b')))+... >= v_p(D) + max(...)` since `D`
accounts for the two fixed rows, so `v_p(X·D·L) <= v_p(N)`.
`p = 31` or `3229`: `X` contributes 268/102 and `v_p(D)=0`; `L`'s exponent is
`max(v_p(sigma(r^b)), v_p(sigma(z^(b'))))`, which is already bounded by the
`N`-exponent (`268`/`102`) via the total-inflow sum; the **lcm** (not product)
with `X` prevents charging these base values twice.
`p = r`: the lcm exponent is `max(b, v_r(sigma(z^(b')))) <= b = v_r(N)`
(total-inflow gives `v_r(sigma(z^(b'))) <= b`); `p = z` symmetrically.
`p = 3`: the inflow sum at 3 caps the lcm exponent by `v_3(N)` (with
`r=3` the base exponent `b` is already `v_3(N)` and
`sigma(3^b) ≡ 1 mod 3`). ∎

**O2 — the obstruction (no unconditional increment).** Since
`L >= lcm(X, r^b sigma(r^b))`, the guaranteed extra factor from the second row
is

```
C_s / gcd(C_s, r^b sigma(r^b) X-accounting),   C_s = z^(b') · sigma(z^(b')).
```

Available certified facts about the second row are only: `z` is a prime outside
`{r,31,3229,7,11,19}`, `z` is not forced to be small, and `b'` is even `>= 4`.

1. **Base-value route fails.** No fixed integer `m > 1` divides `z^(b')` for
   every admissible `z`: the admissible set contains infinitely many primes
   (e.g. primes `z > 10^8` avoiding any finite set), so for any fixed `m > 1`
   one can choose `z ∤ m`; the bound `lcm(LB, z^(b')) >= lcm(LB, m)` would need
   `m | z^(b')`, which fails. The two smallest cases (`z=3`, `81 | z^(b')`;
   `z>=5`, `z^(b') >= 625`) do not support a *uniform* divisor, and
   `y -> lcm(x,y)` is not monotone, so no fixed-factor replacement is valid.
2. **Sigma route fails.** `sigma(z^(b'))`'s factorisation is unknown; its
   non-shared part with `r^b sigma(r^b)·X` can be as small as 1 in the
   available information (it is not bounded below by any certified integer
   > 1). If `z | sigma(r^b)` and `b' <= v_z(sigma(r^b))`, the base value
   `z^(b')` is entirely swallowed and the lcm increment reduces to the
   `sigma(z^(b'))` part, which is uncontrollable.
3. **Sigma-product rows are already subsumed.** The rows
   `sigma(31^268)sigma(r^b) = 3229·A·sigma(r^b)` and
   `sigma(3229^102)sigma(r^b) = C·sigma(r^b)` are divisors of `LB(r,b)` for
   **all 24,492 survivor pairs** (machine-checked). Charging them again would
   be a double charge; they add nothing.
4. **Fixed prefix / Euler / PaidSquares.** `31, 3229` are handled by the
   `lcm(X, sigma(r^b))` in `LB` (the base values and the sigma outputs are
   never multiplied together additively). The Euler slot is not fixed to 61 in
   these subdomains; it contributes only `E = sigma(q^alpha)/2 >= 3` for
   `q ≡ 1 mod 4`, and no fixed common divisor with `LB` is known (`q` is
   unknown, and the same lcm non-monotonicity blocks a uniform factor).
   PaidSquares' 3-square counting is already part of the legal domains
   (`H=3` positive Euler `h <= 212`); it yields no additional paid mass here and
   does not apply to `H >= 4`.

Therefore the second high ordinary base cannot be charged unconditionally from
the available certified data. **The obstruction is the deliverable**, as
instructed.

---

## 2. Exact conditional refinements by the status of 3

`v_3(N) = e3` is even. The three exhaustive subcases are `e3 = 0`, `e3 = 2`,
`e3 >= 4`.

**Subcase A: `e3 >= 4`.** Then `3^e3 | N` and `81 | N`. Since `LB(r,b) | N`,
`lcm(LB(r,b), 81) | N`, and `N >= lcm(LB(r,b), 81)`. This removes exactly
**46 non-3 pairs** (one top pair per base, list stored in the certificate):
non-3 survivors `24,187 -> 24,141`. The base-3 survivor list is unchanged
(`3^b` already makes `81 | LB(3,b)`). `H >= 4` survivor total:
`24,141 + 305 = 24,446`.

**Subcase B: `e3 = 2`.** Then `3^2 ∥ N` and `13 = sigma(9) | N`, so `117 | N`;
`N >= lcm(LB(r,b), 117)`. This removes exactly **51 non-3 pairs**:
non-3 survivors `24,187 -> 24,136`. The witness cannot be `r = 3` here (it
needs `r^4 | N`), so the `H >= 4` survivor total is `24,136`.

**Subcase C: `e3 = 0`.** No fixed extra divisor from the 3 row; survivors stay
`24,492`.

**`H = 3, 3 ∤ h+1` subdomain.** All three high ordinary bases are exactly
`3, 31, 3229`, so there is no second high ordinary base; `e3 = h >= 4` but
`LB(3,h)` already contains `3^h`, so the `81 | N` refinement gives no gain.
The 205 survivor `h` values are unchanged (45 positive-Euler `h <= 212`,
160 negative-class).

Every removed pair is verified strictly: `lcm(LB(r,cap), m) > 10^2400` for the
excluded pair and `lcm(LB(r,b), m) <= 10^2400` at the new boundary, with
`m = 81` (A) or `117` (B). Exact removed-pair lists are in
`certificate_31_268c.json`.

---

## 3. Machine verification

`verify31_268c.py` (stdlib only, `-I -S -B -X int_max_str_digits=0`,
1168 checks, exit 0, ~2.5 s) re-derives from scratch:

* the frozen reference SHA-256 of the task-13 certificate, the prefix
  `A, C, D, X` with `gcd(X,D)=1` and `X·D > 10^1508`;
* the candidate set `S` (`|P|=261`, 58 extras, `|S|=319`, all primes by complete
  trial division) and the paid-cost boundaries `cap(r)` with strict
  `LB(r,cap) <= 10^2400 < LB(r,cap+2)`;
* the exact inherited survivor sets (`24,187 + 305 = 24,492` for `H >= 4`;
  205 for `H = 3`), identical to the step-13 certificate;
* the obstruction subsumption checks on **all 24,492** survivor pairs
  (`3229·A·sigma(r^b) | LB` and `C·sigma(r^b) | LB`) and the declared O2 facts;
* the conditional subcases A and B: recomputed boundaries, removed-pair lists
  (`46` and `51`), strict inequalities, new survivor totals `24,446` / `24,136`,
  and the no-gain facts for base 3;
* subcase C and the `H = 3` subdomain unchanged;
* the final totals and the open map.

Negative control: `tamper31_268c.py` mutates the certificate (subcase-A removed
list, a conditional boundary, totals, obstruction record, H=3 survivor count,
frozen-reference hash); all mutations are rejected.

---

## 4. Exact new sets and open map

| subdomain | before | after this work | status |
|---|---:|---:|---|
| `H >= 4`, unconditional | 24,492 | **24,492** | open; no unconditional gain (obstruction) |
| `H >= 4`, `e3 >= 4` | 24,492 | **24,446** | open; 46 pairs excluded |
| `H >= 4`, `e3 = 2` | 24,492 | **24,136** | open; 51 pairs excluded |
| `H >= 4`, `e3 = 0` | 24,492 | **24,492** | open; no gain |
| `H = 3, 3 ∤ h+1` | 205 h | **205 h** | open; unchanged (no second high row) |

What would unlock an *unconditional* gain: a proof that `3 | N` in the
`H >= 4` layer (then either subcase A or B would apply), or an overlap-control
statement about the second row (e.g. a certified lower bound on
`sigma(z^(b')) / gcd(sigma(z^(b')), r^b sigma(r^b) X)` or on a second base
value avoiding the existing support). Neither is available in the frozen data.

---

## 5. Files, commands, environment

| file | role |
|---|---|
| `verify31_268c.py` | independent stdlib-only verifier |
| `certificate_31_268c.json` | claims bundle (base survivors, obstruction record, conditional subcases, exact removed lists) |
| `build_certificate_31_268c.py` | discovery/packaging only |
| `tamper31_268c.py` | negative control |
| `verify_output.txt`, `tamper_output.txt` | captured outputs |

```powershell
python -I -S -B -X int_max_str_digits=0 verify31_268c.py --quiet   # exit 0, 1168 checks
python tamper31_268c.py                                          # exit 0, mutations rejected
```

Environment: CPython 3.11.9, stdlib only, `-I -S -B`. No probabilistic
primality; no factor bank / Factordb / external data in acceptance.

**Honest status:** VERIFIED CONDITIONAL (scoped). No new unconditional survivor
exclusion; the second-high-base obstruction is certified; the exact conditional
survivor sets for `e3 in {0, 2, >= 4}` are recorded; key `(31,268)` and all
shards remain OPEN.
