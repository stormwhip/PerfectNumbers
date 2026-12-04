# f12/h72: prepaid disjoint Euler roles and shortest exterior windows

Scope is only exact rows `19^30,T^12,130027^72` in the canonical `(19,30)` branch under `N≤10^2400`. The f12/h72 cell remains **OPEN**. The `h48` result shows how to force an anonymous emitter into one short cyclotomic residue class; this sibling instead requires retaining all three emitter roles. No factoring or stock search was run here. B confirmed ownership of h78 and relinquished h72.

## Paid inputs and Euler positions

`floor10(X,D,XD)=(867,823,1690)`. The target gaps at `(T,130027)` are `(11,71)`. Assign exact anonymous output to the two peeled blocks `Z13=Φ13(T)` and `Z73=Φ73(130027)` after removing fixed rows and the distinct proved owners `17970716453,854308671269`, with multiplicities. Replay checks the exact product, coprimality, the absence of each index prime from its own block, and both nonsquare assertions. The blocks have floors 433 and 368; each admits an ordinary parity top-up of at least `10^6` by exact trial of the admissible progression. No top-up of a possible shared emitter block is assumed.

The named ordinary prices and unrestricted ordinary rebates give a rational raw floor of `2481`; the minimum over nonlinear and named Euler placements still has floor `2469` and is compared strictly to `10^2400`. For an **unnamed internal linear** Euler prime, exact `q=−1 mod M, q=1 mod 4·idx` and the reciprocal class `Z/q=−Z mod M, Z/q=1 mod 2·idx` retain 112 coordinates. The shorter side is tested only when it has ≤2500 integers; otherwise the coordinate is retained.

For an **exterior linear** Euler prime, the unique ordinary emitter either is named or is anonymous. The named case is exhausted over all affordable exact even heights, holding out only that owner's net price; the case has zero unresolved coordinates. The three anonymous roles are: emitter base divides `Z13`, divides `Z73`, or divides neither. Pairwise coprimality makes these exhaustive and disjoint. In each role the other blocks and their parity top-ups, all prepaid named input and the separate named minimum extra powers are disjoint from `q*r^a`. This gives respective upper budgets of decimal floors `1114,1049,674`. Combining `qH<3r^a/2`, the discrete emitter-return mass `H`, and the generic Euler price leaves 621 return coordinates before the finite shortest-window step; the three roles retain 149,308 / 139,087 / 43,433 compatible return shapes, counting repetitions across coordinates and roles.

## Exact short proof and obstruction to full transfer

[Transfer1272.py](Transfer1272.py) finds the union maximum of the three anonymous odd-multiplier windows for each coordinate. It only scans a coordinate if that **global** maximum is ≤4095 and there is no unresolved named emitter. The 15 eligible coordinates cover 1,937 multipliers after exact valuation filtering. A Fermat failure proves composite; passes are retained unless every affordable odd emitter order is infeasible. The latter uses `3^(d−1)≤max_role budget/q`; that is a conservative necessary bound even if the actual base is much larger. The cold run exited zero in 125.47 s. Exactly 12 exterior placements were eliminated, leaving 609 of the 621 projected exterior coordinates. Six candidates remain in the three short coordinates `(1,9)`, `(4,69)`, and `(7,47)`; the coarse order guard alone excluded none of the six. These are exclusions only of an **exterior linear placement**; do not subtract them from internal coordinates or from whole second cells.

A direct transfer of the h48 emitter enumeration cannot be used globally. Only 15,416 `Z13` shapes and 11,064 `Z73` shapes satisfy both `2q₀H>3Z` and `0<budget/(q₀ Z)<H` (the precise prepaid hypothesis that forces `r<H`). Some global multiplier caps have 144 digits, while many internal divisor ranges exceed the finite cutoff. The next potentially useful step would be proving whole groups of emitter shapes absent from order sharing or compulsory placement, not scanning the large intervals. This report does not claim that step.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/Transfer1272.py
```
