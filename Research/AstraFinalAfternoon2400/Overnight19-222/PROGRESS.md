# PROGRESS — Overnight19-222 (task-4) — FINAL

Session clock ~2026-11-28 23:45 +08:00. Hard stop 06:45. Status: **delivered, NON_CLOSED**.

## Deliverable
- `Overnight19222.json.gz` (128533 bytes, SHA-256
  `11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b`): five exact open
  branches, forest certificates, both recurrence floors, 409 ECMP chains, SHA-256-pinned
  sealed reduction artifacts.
- `VerifyBounds19222.py` (SHA-256 `c8a764da…f3d180`) exit 0: independent first/second/third
  domain re-derivation (53/144, 47/192, 36/146, 28/113, 14/60, 10/44), frozen-split join
  (remaining = exactly {2,16},{10},{6,10}), forest validation, both accepted recurrences,
  prime evidence exactly consumed, exact integer comparisons.
- `CheckBounds19222.py` (SHA-256 `14183d36…6fc519`) exit 0: separate from-scratch state,
  forest, DP and prime audit implementations; reproduces every floor.
- `REPORT.md` — full account, obstruction analysis, conditional exclusions.

## Final bounds (strict, both recurrences agree, all < 10^2400)
(1,22;2) 10^1605 (gap 795) · (1,22;16) 10^2224 (gap 176) · (18,2;10) 10^1714 (gap 686) ·
(18,22;6) 10^2189 (gap 211) · (18,22;10) 10^2311 (gap 89).

## Conditional exclusions (rigorous, arithmetic verified)
(18,22;6) impossible if Euler ∤ D and the square-part root of D is ≤ 10^51;
(18,22;10) impossible if Euler ∤ D and the square-part root of D is ≤ 10^189.

## Why not closed
Uncovered D-mass consists only of published `CF` cyclotomic cofactors: Phi_17(U) 195-digit
cofactor, Phi_7(V) 124-digit cofactor, Phi_11(V) 224-digit cofactor. No sealed or harvested
certificate prime divides them beyond the known small primes; every cheap sigma-chain extension
saturates (new factors are already forest nodes). Closing the key needs new large
factorisations, not available with the deterministic/short-ECM tooling in this environment.

No unverified claims; no shared files edited; nothing committed.
