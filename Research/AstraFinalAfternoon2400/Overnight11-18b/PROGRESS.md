# PROGRESS — root3-twelve, task-21 ((11,18) fully-factored fibers)

## 23:31 — setup
Claimed task-21; created Overnight11-18b. State: rows=[(11,18),(t,F)],
t=sigma(11^18)=6115909044841454629; D fully factored for F=1,2,4,10,22,28 via
OvernightEvidenceAudit/bank/factor_dump.json (for odd F the dump's sigma-D has an
extra factor 2; adjusted to Compose's sig_odd D).

## 23:34 — direct forest bounds
Build.py: roots = all D prime factors (exact multiplicities, product == D);
owners discovered from the bank with exact divisibility + primality certificates.
Six floors (both recurrences): 241, 449, 856, 1663, 1375, 1879 -> all < 10^2400.
Build2.py targeted iterative owner growth (witness-directed): improves to
515, 1154, 1298, 1942, 1772, 1992 (bounds_iter.json) -> still all < B.

## 23:37 — nested splits
Build4.py splits on the largest compulsory root z: every admissible f = v_z(N)
with X*z^f <= B needs a child leaf; others are closed by size. Most children
close with floors 2400-4435, but each split leaves open children:
F=22 z(409d): f=1,2 open (f=2 floor 2271);
F=28 z(512d): f=1 open (floor 1757);
F=10 z(33d): f=1,2,4,6 open (f=1 floor 2393, 7 decimal digits short);
F=10 z(25d): f=1,6,10 open.  All < B -> NO fiber closed.

## 23:40 — verified no-go
Verify21.py cold-verifies all recorded direct leaves and every split child from
frozen data + in-repo ECPP chains (no bank): `python -I -S -B -X
int_max_str_digits=0 .../Verify21.py` exit 0 in 12 s. Report.md documents the
no-go, the exact bound table, the limit (unfactored large cofactors of
(z+1)/2 and Phi_d(z) in the remaining children), and the "not proved" statement.
No key/shard closure claimed; no shared file edited.
