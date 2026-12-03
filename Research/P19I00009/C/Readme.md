# P19_I00009 — exact first height 18

**The whole second cell h48 is excluded. The first height 18 and the shard remain open.** This packet starts from the pinned [`Root1930` residual](../../Dec04Frontier2400/Root1930/Proof.md) at main `52f4c867` and the audited [coverage set](../../Dec04Frontier2400/PairedAudit/Frontier.py). Put `T = σ(19^30) = 243270318891483838103593381595151809701`, `S = 42409`, and let `h = v_S(N)`. The original scope of every result is `19^30 ‖ N`, `T^18 ‖ N`, `S^h ‖ N`, `N ≤ 10^2400`.

| Cluster | Original live h | Current deduction |
|---|---|---|
| S is the Euler prime | 1, 9, 13 | `3 ∤ N` for 9 and 13; h1 unaffected by this check |
| h+1 odd prime | 2, 4, 6, 10, 12, 16, 18, 22, 28 | h28 must have a linear Euler prime |
| h+1 odd composite | 8, 14, 20, 24, 26, 32, 34, 48 | h26,32,34 must have a linear Euler prime; h48 must have a linear **exterior** Euler prime |

[Profile.py](Profile.py) recomputes the 20-cell complement of the listed whole-cell exclusions in the [older receipt](../../Dec04Frontier2400/Root1930/Receipt.jsonl) and writes the [cluster profile](Profile.json), including the exact first two large prime debts and baseline free-digit counts. Neither this profile nor the producer traces authenticate a new tree.

## Cold partial proof

[FixedEuler.py](FixedEuler.py) uses stock prime verification for named forced factors and exact partial abundancy. Every listed mandatory prime has even exponent at least 2. At h9 adding `3²` alone makes the lower abundancy exceed 2. At h13 adding `3⁴` suffices, or, if `v3=2`, `σ(3²)=13` forces `13²`, giving the same contradiction. These support restrictions are on the original cells, not assumptions on their search children.

[Linear.py](Linear.py) and the [owner lists](LinearOwners.json) separate the Euler alternatives. With `X` the product of exact inputs and `Y` the outstanding `T,S` output, [named-owner plus generic ordinary pricing](../../Dec04Frontier2400/Root1930/LeadCells/ManyTargets.py) gives a baseline from `X Y²`; its `nl` refund includes all named owners at admissible Euler heights (even a named linear owner, conservatively) and all unnamed nonlinear Euler possibilities. For unnamed linear `q`, `M | (q+1)/2` equals its two-target return. It pays at least `q/M²` and `q ≥ max(3,2M−1)`. If `q` divides a fixed output `Z`, the odd divisor cofactor `c=Z/q` is in the positive class `−Z (mod M)` and lies in `[ceil(Z/cap), floor(Z/q0)]`, where `cap=B/X` and `q0=max(3,2M−1)`. Short windows are checked by actual division, including the Euler congruence (a failed Fermat check only rules out a composite); a long window keeps the entire conservative refund. Thus no tentative primality or unsearched range is used as a negative. If `q` divides no fixed output, it has a unique ordinary emitter. Use the [existing inline two-row cost lemma](../../Dec04Frontier2400/Root1930/LeadCells/Proof.md#L13): its refund is bounded by both the linear single-row cap and `3 M² (Y/M)/(2 q0²)` times at most the largest paid named-ordinary minimum, replacing rather than charging the emitter twice.

All floors below are floors of certified lower bounds, independently recomputed using integer/rational arithmetic, not logarithmic rounding. Each column is an alternative, not an additive bound.

| h | Nonlinear or named Euler | Unnamed interior linear | Unnamed exterior linear |
|---:|---:|---:|---:|
| 48 | **2735** | **2405** | 2301 |
| 34 | **2558** | 2228 | 2156 |
| 32 | **2508** | 2167 | 2103 |
| 28 | **2427** | 2084 | 2032 |
| 26 | **2407** | 2066 | 2020 |
| 24 | 2377 | 2042 | 1999 |
| 22 | 2359 | 2017 | 1971 |
| 18 | 2301 | 1962 | 1931 |

At h48 only exterior `q ∥ N` remains. The initial conservative exterior search leaves 241 ordered demand pairs `(v_T((q+1)/2),v_S((q+1)/2))` (not 241 candidates for `q`). The inclusive `v_S` intervals for `v_T=4,…,14` are `[43,47]`, `[34,47]`, `[26,47]`, `[18,47]`, `[9,47]`, `[1,42]`, `[0,33]`, `[0,25]`, `[0,17]`, `[0,9]`, and `[0,0]`, respectively. `q` does not divide the product of the three fixed sigma outputs. In the other four linear-only cells, both interior and exterior positions remain to be considered; the pricing result does not certify existence of any such prime. At h48 both nonlinear and all linear-interior alternatives also exclude a named Euler because named alternatives were included in the nonlinear-or-named column.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Profile.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/FixedEuler.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Linear.py --check
```

## h48: exact exterior multiplier windows

[Exterior48.py](Exterior48.py) tightens the exterior alternative to **204** demand pairs and proves **`10^349 < q < 10^512`**. For each `M=T^j S^v`, simultaneously impose the ordinary top-up mass of the known owners (none can be Euler), the solo lower bill proportional to `q/M²`, and the emitter-joint lower bill proportional to `2q²/(3 M Y)`. The last bill removes only the actual emitter's prior generic or named charge as in [the two-row lemma](../../Dec04Frontier2400/Root1930/LeadCells/Proof.md#L13). Solving these inequalities for `q` by floor and integer square root gives the exact inclusive upper endpoint for each window. The representation `q=2M m−1` requires `m` odd and coprime to `TS` because these are the *exact* return valuations; the endpoints are moved inward to the first and last such multiplier. Interior values are not factored or scanned and the 204 windows are still necessary domains, not 204 prime candidates. Use the following cold check, with `--windows` to emit all intervals.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48.py --check
```

The [post-reserve finite scans](ReserveMethod.md) and two [selected 10B-parity scans](Exterior48SelectedReceipt.json) left exactly `(5,41),(6,33),(7,25),(8,16),(9,8),(10,0)`. The [reciprocal emitter proof](Emitter48Reciprocal.md) empties all 131,858 needed CRT classes, excluding the whole exterior case. The [independent direct-only argument](Emitter48Topup.py) also excludes all 30 windows at the earlier reserve stage (`--all-reserve --check`): 372 shape occurrences, 5,626,936 lifted classes, no affordable residue. The [compact whole-cell verifier](Close48.py) recalculates the 150-coordinate priced predecessor directly and retains 37 reserve windows, all of which it closes with **8,659,916** exact lifted classes across 573 return-shape occurrences. This route needs no Euler-candidate scans, no GMP, and no 10B parity strengthening. The [ordinary emitter-order masks](Emitter48Plan.md) and any partial window scans are superseded for this cell. Both [unmasked](Exterior48Checkpoint.py) and [masked](Exterior48Masked.py) resumable drivers preserve bounded tiles without crediting unfinished windows.

## Producer searches (not new proof credit)

[V22.tsv](V22.tsv) is a diagnostic snapshot: all 20 exact root seeds were tried locally via WSL/GMP V22. Common settings: `--adaptive --propagate --blocks --cyclo-supply --joint-cyclo --lte-supply --price --supply --forest 32 --knapsack 3000 --trial 75000 --nodes 100000 --depth 256`, respective historical local `--factor-cache` and `--prime-candidates`, and the per-row seconds budget. Every root produced an `OPEN` tree; timed budgets make node counts machine-dependent. Narrowest outputs were 174 leaves (h34), 373 (h48), 417 (h26), 419 (h13); counts are not comparable measures of closeness across different trees/budgets. Two longer reruns with the proved `ban 3` and a 35-second/200,000-node budget also stayed open: h13 793 leaves and h9 1,725. [OrderScout.py](OrderScout.py) separately found no mandatory receiver with an ordinary-emitter order obstruction using the tried hints and existing registries; this negative discovery does not constrain the mathematical scope. Local generated trees and producer hints are intentionally untracked.
