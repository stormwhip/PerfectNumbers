# P19_I00009/D — priced ownership, capacity, and an exterior emitter reserve

Base: `52f4c867` (`origin/main` at worktree creation). This packet concerns actual `(19,30)` cells, not constructed demand vectors. No whole key or shard closure. The exact 53-cell residual is reconstructed from the frozen [PR #34 projection](../../Dec04Frontier2400/PairedSnapshot.md) by the [survey helper](Survey.py); historical proof trees are not all rerun by this packet.

## Same-input joint price

The analysis follows the disjoint-pool accounting of [ExactPricing2400](../../ExactPricing2400/Proof.md#L17-L49) and the same-budget comparison requirement of [GeneralTheory2400](../../../Documentation/GeneralTheory2400.md#L38-L54). It reuses the full ordinary/nonlinear finite rebate enumeration in [PairedPrice](../../Dec04Frontier2400/Root1930/LeadCells/PairedPrice.py#L65-L89) and the large-target order proof in [Root1930](../../Dec04Frontier2400/Root1930/LeadCells/Proof.md#L5-L13). Multipliers on the two integer return targets are exactly two in exponent units; this packet does not claim an optimized abundance dual.

Write `X` for the fixed powers, `D` for their odd sigma product stripped of all fixed bases, `Y=T^g S^k` for the exact remaining two-target demand, and `B=10^2400`. Name a certified subset of the prime owners of `D`. For every ordinary owner `r` enumerate **every** affordable legal even exact input `W=r^e`; reject individual excess at any exact fixed prime. Its price is `z=W/H²`, `H` the exact two-target return mass. Let `c_r` be its minimum ordinary price and `a_r` its minimum top-up `r^(e-v_r(D))` from those same choices. Write `A` for the unnamed part of `D`, `E=∏a_r`, and `L` for the same generic ordinary rebate bank (all named bases removed). Then `raw=X Y²∏c_r/L`. For fixed Euler the two-target capacity variant also jointly truncates the cumulative owner return at the residual caps, including 19 as an unpriced capacity axis; [Capacity.py](Capacity.py) finds no net gain on the three fixed-Euler cells, with floors 2040, 2163, 2210 unchanged. It never charges 19 twice.

When Euler is unknown, the [joint replay](Linear.py) covers the following alternatives:

1. **Any named Euler, or unnamed nonlinear Euler.** For a named Euler, replace its own ordinary minimum by the minimum of its exactly enumerated Euler columns, including height one. For an unnamed nonlinear Euler, use the certified separate generic rebate. Therefore the joint minimum covers named linear Euler even though the anonymous internal calculation below strips named primes. In the inherited [ManyTargets](../../Dec04Frontier2400/Root1930/LeadCells/ManyTargets.py#L61-L94) and [OwnerReserve](../../Dec04Frontier2400/Root1930/LeadCells/OwnerReserve.py#L60-L86), the final minimum likewise covers named height one via the `special` column; the isolated generic linear number should not be interpreted as covering this case by itself.
2. **Unnamed internal linear Euler.** With `M=T^j S^v` supplied to the fixed targets, `q≥q0=max(3,2M−1)` and `q≡−1 (mod M)`. It divides one fixed sigma block after stripping named/fixed bases. The positive cofactor must be at least `(-Z mod M) or M`, so retain the discount `M²/q0` only when the corresponding integer product fits.
3. **Exterior linear Euler, unnamed emitter.** Since `q∤D` and `v_q(N)=1`, exactly one unfixed ordinary row emits it. Its target return `H` divides `Y/M`; `qH≤σ(W)<3W/2`. Also `qW≤floor(B/(X(D/A)E))`: reserve each named owner's bottom input, then the remaining anonymous pool contains both distinct powers `q` and `W`. The standalone arithmetic bound `q≤floor(B/(XD E))` holds even if the emitter shares bases with `D`; it does not assert coprimality between this emitter and `D`. Enumerate divisors of `Y/M` up to the bound on `H` implied by these inequalities. In the price, replace this emitter's own generic row with its joint inequality; retaining its individual generic rebate in `L` is only a weakening. Other prices remain unchanged.
4. **Exterior linear Euler, named emitter `r`.** Enumerate every already affordable ordinary column at `r`. Its own return and Euler's return must fit the joint capacities, and `q r^(e-v_r(D))∏_{s≠r}a_s ≤ floor(B/(XD))`. Strip the output of this exact emitter column of the booked and fixed prime pools (and any further common factor with `D`); the exterior `q` survives. Apply the same positive cofactor test. Replace the named owner's own price with the actual column price `z`, so the discount relative to raw is bounded by `min(M²/q0,(M²/q0)c_r/z)`. It is not compounded with the old refund, only intersected as an alternative bound.

For the matched comparator replace the exact premises of steps 3–4 by the prior generic bound `min(M²/q0, 3 M²(Y/M) max(1,max c_r)/(2q0²))`, without changing the fixed rows, certified owner set, nonlinear option or generic ordinary bank; use the original unstripped blocks in step 2. The replay requires the refined bound to be at least that comparator. [Linear receipt](LinearReceipt.jsonl) records integer decimal floors: use the rational comparisons, not the printed floors, to test `N>B`. Largest cross-cell gains are `18/28:2182→2271`, `18/22:2071→2131`, `12/50:1840→1898`, `12/64:2005→2047`, `18/32:2119→2154`. These are lower-bound gains, not exclusions of original second cells.

## Replay

From the repository root, Python 3.11+, assertions enabled:

```text
python -I -S -B Research/P19I00009/D/Capacity.py
python -I -S -B Research/P19I00009/D/Linear.py 18:48 12:78 12:72 12:70 18:34 18:32 18:28 12:64 18:22 12:54 12:50
python -I -S -B Research/P19I00009/D/Exterior48.py
python -I -S -B Research/P19I00009/D/Exterior48.py --extra
```
