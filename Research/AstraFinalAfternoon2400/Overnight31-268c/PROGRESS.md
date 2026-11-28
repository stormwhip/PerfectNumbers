# PROGRESS — task-17 (31,268) second-high-base attempt, Overnight31-268c

Worker: root31-268. Branch: overnight-frontier-2400 (no switches, no commits).
Target: push the paid-cost method on the (31,268) first-fiber survivors
(H>=4: 24,492 (r,b) pairs; H=3, 3∤h+1: 205 h values). Hard stop 06:45.

## Update 1 — 2026-11-28 23:30 +08:00

Claimed task-17. Re-derived the safe two-row divisor and analysed the overlap:

For a second high ordinary row z^(b'),
    X * D * lcm( r^b sigma(r^b), z^(b') sigma(z^(b')) ) | N
(prime-exponent proof; the lcm with X prevents charging 31/3229 twice).

Obstruction found and proved: no unconditional increment follows, because
* no fixed integer >1 divides z^(b') for all admissible primes z (z can avoid
  any fixed m), and lcm non-monotonicity forbids replacing it by 81/625;
* sigma(z^(b'))'s non-shared part has no certified lower bound;
* the sigma-product rows sigma(31)sigma(r)=3229*A*sigma(r) and
  sigma(3229)sigma(r)=C*sigma(r) are already divisors of LB(r,b) for all
  24,492 survivor pairs (machine-checked), so they cannot be charged again;
* Euler slot / PaidSquares give no fixed common divisor.

## Update 2 — 2026-11-28 23:40 +08:00

Exact conditional refinements by the status of 3 (exhaustive: e3=0,2,>=4):

* e3 >= 4 => 81 | N => lcm(LB,81) | N: exactly 46 non-3 pairs excluded;
  non-3 survivors 24,141; H>=4 total 24,446.
* e3 = 2 => 117 = 9*13 | N => lcm(LB,117) | N: exactly 51 non-3 pairs
  excluded; H>=4 total 24,136 (witness r=3 impossible there).
* e3 = 0 => no fixed extra divisor; unchanged 24,492.
* H = 3, 3∤h+1: exactly three high bases, no second row; LB already contains
  3^b so 81 gives no gain; 205 h survivors unchanged.

Deliverables:
* certificate_31_268c.json (base survivor structure, obstruction record,
  conditional subcases with exact removed-pair lists),
* verify31_268c.py (independent stdlib verifier; `python -I -S -B -X
  int_max_str_digits=0 verify31_268c.py --quiet` -> exit 0, 1168 checks,
  ~2.5 s),
* tamper31_268c.py (6/6 mutations rejected), REPORT.md with the charged-twice
  vs shared accounting and the open map.

Status: VERIFIED CONDITIONAL (scoped). No unconditional new exclusion (the
obstruction is the result); conditional sets recorded; key (31,268) and all
shards remain OPEN. No shared files edited; no commit.
