# Round 5: simultaneous two-target returns for the low `(7,24)` firsts

Scope: odd perfect `N ≤ 10^2400`, `7^24 ∥ N`, `19 ∤ N`, `f=v_Q(N)∈{2,4}` for `Q=31280679788951`. For each `f`, let `P` be the corresponding [Round 4 pivot](../Round4/LowSeven.md), and `g=v_P(N)`. The [cold replay](JointLow.py) accepts the same exact second domains and exclusions as [Round 4](../Round4/LowSeven.py). Round 5 adds **no second-cell, whole-first, key, or shard closure**. It does exclude 1,103 concrete third cells in six small-pivot subdomains.

## Paired input calculation

For an unfixed prime base `r` with true length `H`, use its exact remaining contribution pair `(i,j)=(v_Q(σ(r^(H−1))),v_P(σ(r^(H−1))))`. Either component can be zero, but not both for rows needed in this return calculation. A positive component at `q` has an exact order `d>1` modulo `q`, with `d|H` and `d|(q−1)`: the `r≡1` length contribution is impossible since `H≤5031<q`. The component equals `v_q(r^d−1)` by lifting because `q∤H`. The paired positive residue sets are joined by CRT modulo `Q^i P^j`; a zero component imposes no positive congruence.

Price a class at `h`, the smallest parity-compatible multiple of the positive orders: `h=lcm(d_Q,d_P)` if already of the appropriate parity, or twice that odd lcm for an Euler row. A length divisible by 4 cannot be Euler. Thus `h|H`; the true row is necessarily a candidate when shortened to `h`, since `h` is divisible by each positive order and `σ(r^(h−1))|σ(r^(H−1))`. Exact positive valuations are enforced at `h` by checking nonvanishing one power above, and a zero valuation at the shortened length is required for the zero component. This last constraint is a **relaxation about the possible true length**, not a claim that every candidate works at all multiples of `h`. The candidates also satisfy explicit absence filters, parity and deterministic primality for `r<2^64`; larger integers passing the filters are still relaxed candidates.

For each class enumerate the least affordable residue representative at or below the exact cap; discard progressions when their monotone input cost cannot improve. For each `(i,j,u)` retain the minimum `r^(h−1)`, where `u` marks Euler. A two-quota integer DP multiplies costs **across rows**, paying **one** CRT-priced cost for a row that hits both targets. It permits repeated bases, so this is a rigorous relaxation, not an exact solution of the whole completion problem. Its Euler count is at most one, or zero when already fixed. Bounds from independent methods are combined by **max**, not multiplied. As a diagnostic, tie-break the cheapest relaxed partition toward fewer shared rows; among the 36 cells, 30 cheapest partitions require at least one shared row. Thus simply multiplying the separate minima would not be justified.

## Exact scope and limiting values

All 26 surviving `f=2` second cells and all 10 surviving `f=4` second cells were checked, with zero new closures. The paired **input-only** decimal floor improves the max of the two independent filtered input floors in 35/36 cells (tie `f=2:g=1`, with zero remaining debt at `P`). This is not a gain over the strongest existing forest lower bound. For example:

| `(f,g)` | Independent `Q`, `P` floors | Paired input floor | Fixed-output bare floor |
|---|---|---:|---:|
| `(2,2)` | 112, 121 | 134 | 154 |
| `(2,4)` | 161, 219 | 233 | 253 |
| `(4,2)` | 221, 234 | 274 | 294 |
| `(4,4)` | 328, 447 | 488 | 508 |
| `(2,46)` | 1195, 2288 | 2302 | 2322 |
| `(4,20)` | 1180, 2152 | 2193 | 2213 |

## Bounded fixed-row experiment

Where a small prime from `(3,5,17)` is forced by exact fixed outputs, split on the first such prime in that order. Generate the full directly compatible third domain under the same bans and strict bare tail; test all those children for exact local abundance/absence using additional fixed outputs at the small labels `(3,5,11,13,17,23,29,31)`. When Euler is already assigned all other positive valuations are even; when not, a prime `≡3 mod 4` still needs at least two. Use exact fixed valuations and an optional conservative cap of 24 for the fixed-row abundancy exponent to reduce cost. The first eight compatible third heights per axis are targeted for a paired run, skipping ones already closed locally; no further third height is claimed jointly tested. The full exact domains and residual lists are printed by `--fixed`.

There were 21 eligible axes and 9,646 directly compatible third cells. All 1,103 new local exclusions were on six `f=2` axes pivoting on `3`:

| `g` | Directly compatible `v₃(N)` | Excluded locally | Remaining |
|---:|---:|---:|---:|
| 2 | 1176 | 92 | 1084 |
| 5 | 1099 | 513 | 586 |
| 14 | 867 | 341 | 526 |
| 20 | 712 | 75 | 637 |
| 32 | 402 | 32 | 370 |
| 38 | 247 | 50 | 197 |

The five `f=2` axes pivoting on `17` and ten `f=4` axes pivoting on `5` gained no closure. None of the large residual domains is inferred infeasible. Within the 168 targeted first-eight third cells, local tests closed 11; paired CRT was actually called on the other 157 and closed none. The exact residual across these 21 axes is 8,543 third cells, 8,386 of them unpriced by paired CRT. This tests paired **input** only; no shared-output bound or full triple-target quota was run. Full isolated replay with `--fixed` took 81.55 seconds.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round5'
python -I -S -B "$d/JointLow.py"         # all 36 second cells
python -I -S -B "$d/JointLow.py" --fixed # also full local/168 targeted third cells
```
