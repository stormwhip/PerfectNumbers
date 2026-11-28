# PROGRESS — task-13 (31,268) small-high-base classification, Overnight31-268b

Worker: root31-268. Branch: overnight-frontier-2400 (no switches, no commits).
Target: canonical (31,268), first fiber v_3229=102; open subdomains H>=4 and
H=3 with 3∤h+1. Scoped classification of the PR#15 small-high-base witness.
Hard stop 06:45.

## Update 1 — 2026-11-28 23:00 +08:00

Claimed task-13. Read the PR#15 programme: SmallPivotRange.md, SmallHigh.md,
PivotBuckets.md, ThirdBaseThree.md, PaidSquares.md, TwoHigh31.md, and the
existing (31,268) audit receipts (Union73 = 73/76 first fibers, open
{102,156,210}; Euler masks; Upper/Broad/Extended forest packets).

Key point recovered: the task's "at most 423 small candidate bases / at most
94,691 pairs" are only loose upper bounds. Exact recomputation gives:
* |P| = 261 (odd primes <=1700 excluding 7,11,19,31),
* 81 admissible sources x = 2 mod 3 with gcd(F(x),7*19)=1,
* 58 extra candidates r>1700 (unique r | F(x), r != 3229),
* |S| = 319 (not 423), max candidate 2,507,473 < 10^8.

Fixed prefix recomputed: A=Phi_269(31)/3229 (397 digits), C=Phi_103(3229)
(358), D=AC (755), X=31^268 3229^102, X*D > 10^1508.

## Update 2 — 2026-11-28 23:20 +08:00

Result (all machine-verified):
* paid cost LB(r,b) = D * r^b * lcm(X, sigma(r^b)) | N;
* non-3 bases: 318 bases, 132,796 legal (base,exponent) pairs, 108,609
  strictly excluded by LB > 10^2400, 24,187 survivor pairs (even b in
  [4, cap_r], caps 68..634);
* base 3: H>=4 context legal 306 / excluded 1 (h=932, LB floor 2401) /
  alive 305; H=3, 3∤h+1 context legal 205 / alive 205;
* H>=4 survivor pairs total 24,492; H=3,3∤h+1 survivor h values 205
  (45 positive-Euler h<=212, 160 negative-class);
* total strict pair exclusions 108,610.

Files: certificate_31_268b.json (builder build_certificate_31_268b.py),
verify31_268b.py (independent stdlib verifier, `python -I -S -B -X
int_max_str_digits=0 verify31_268b.py --quiet` -> exit 0, 2470 checks, ~1 s),
tamper31_268b.py (6/6 mutations rejected), REPORT.md with the exact survivor
and open-subdomain map.

Scope: classification only; key (31,268) and all shards remain OPEN; no shared
files edited; no commit.
