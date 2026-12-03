# Below `10^546`: projected arithmetic costs and a sharper free-owner bound

The [proved `10^546` endpoint](FinalSatelliteProof.md) uses `K=10^132`. All lower endpoints in this note are **plans**, not exclusions. [OwnerBandPlan.py](OwnerBandPlan.py) prices both exact CRT orientations, uses the corrected `K_A=floor(K R_C/R_A)`, checks the original-floor C census separately, and refuses any new nonempty roughness scan. Its planning cap is negative, so it does not build or enumerate CRT lists even when a nonempty interval's projected count rounds to zero. The reported costs are deterministic projections, not actual candidate counts. An optional `--delta 15 20` invocation prices only unchecked y-oriented intervals after exact key, power and overlap matching against the pinned [Q546 receipt](Budget132Q546SatelliteCorrected.json). At `Q=2·10^545`, the projected new total is 118,821,874, with the largest new segment 86,555,411 for c11. At `1.5·10^545`, these rise to 162,613,939 and 114,838,448 respectively. At `10^545`, the largest new segment is 165,507,571. This is an interval plan only.

| `Q` | Assumed `K` | A bins | Largest projected join | Key |
| --- | --- | ---: | ---: | --- |
| `10^546` | `10^132` | 11 | 42,770,402 | `(269,11,1)` |
| `3·10^545` | `10^132` | — | 97,863,891 for c11 | `(269,11,1)` |
| `10^545` | `10^132` | 12 | 208,277,974 | `(269,11,1)` |
| `10^545` | `10^136` | 10 | 208,277,974 | `(269,11,1)` |
| `10^545` | `10^140` | 8 | 1,114,039 | `(269,11,1)` |
| `10^544` | `10^132` | 12 | 939,833,080,396 | `(269,19,2)` |
| `10^544` | `10^136` | 10 | 1,014,246,099 | `(269,11,1)` |
| `10^544` | `10^140` | 8 | 75,898,651 | `(269,11,1)` |
| `10^543` | `10^136` | 12 | 4,939,049,130 | `(269,11,1)` |
| `10^543` | `10^140` | 10 | 4,939,049,130 | `(269,11,1)` |
| `10^543` | `10^144` | 9 | 508,870 | `(269,7,1)` |
| `10^542` | `10^144` | 9 | 2,551,705 | `(269,7,1)` |
| `10^540` | `10^148` | 9 | 9,130,514 | `(269,7,1)` |

The dominant low band is no longer the old c11 **square** bin. The c11 squarefree supplier is `r^16` with order 17. At `Q=10^545` and `K=10^132` through `10^136`, `r` is limited from below by the order bound, not the price bound; stronger mass does not change that interval until the price bound becomes active. With squarefree completion `y=A/r^11`, the necessary resource inequality is `L Q K R_C A ≤ B r^6`. Reusing the entire already-tested c11 window at `Q=10^545` would require a true mass bound above `1.3673·10^139`; at `10^544` the corresponding threshold is above `1.3673·10^140`. The naive multiplier cap for the new supplier is already more than `3·10^12` at `10^545`, so enumerating all multipliers is not a substitute for the old join.

## Tested sharper free-owner bound

The [default-off verifier option](SmallBudget.py) replaces the uniform bound `(r/(r−1))^k` by an exact upper envelope on **distinct** unseen bases, using each node’s already-selected owners. Let `b_1<b_2<…` be the least available bases at or above `r`, excluding banned, fixed and already-paid bases. Above the sieve the envelope permits all odd integers, including composites. Any true additional small owner pays at least its square; for a support of size `j`, its sorted bases dominate `b_1,…,b_j` termwise. Buy as many of these cheapest squares as the residual mass allows. The corresponding product of `b_i/(b_i−1)` upper-bounds all admissible abundance contributions. The envelope is monotone as `r` increases, so it justifies stopping the remainder of the free branch. Unselected large satellites still remain in the separate large tail.

Exhaustive toy subset enumeration verified the envelope, and a cold historical-scale `K=10^80`, `Q=10^571` mass replay used 48,268 instead of 62,267 DFS nodes (22.5% fewer), with the same exact contradiction. At `K=10^128`, `Q=10^546` with all sixteen satellites, the sharp envelope also passes: 1,718,682 nodes and 15,487 distinct-tail prunes, versus 2,172,500 baseline nodes at `Q=10^550` (roughly 21% fewer; the thresholds differ). The legacy default and frozen cutoffs are unchanged. This optimization tightens the free-owner search without changing the resource inequalities for A. A stronger follow-up is to certify the one needed **source-specific** c11 mass threshold, rather than raising uniform K for every bin: carry fixed free-owner profiles into a proof of the threshold above, and reprice other bins at `10^132`. Neither that sharper proof nor a new lower cutoff is claimed here.

The first `10^136`/`10^544` frontier had selected owners `3^6,1093^2,398581^4,1866871^4,41^16,5^2,71^12,7547^4`. Its [newly checked divisors](OwnerProfile136.json) force nine distinct additional ordinary owners. Their independent audit gives a selected-plus-forced input mass strictly above `10^324`, closing this **named profile** at once; it does not certify the remainder of the DFS. Run [OwnerProfileAudit.py](OwnerProfileAudit.py) with no flags to verify all proposed hint divisibilities and this named-profile contradiction. A second free-scan frontier at DFS node 787,853 selected `3^22,1001523179^2,61^12,47^28,5^2,787^4,6101^4`. Its exact hints force a selected-plus-forced mass above `10^275`. The first frontier appeared at node 489,234. `--all` replays the complete exact DFS at `Q=10^544`: **mass > `10^136`** for bases `≤4,999,999,999,999` plus 23 certified satellites, in 2,991,451 nodes with 27,425 distinct-tail prunes. Largest selected free prime: 184,013; maximum simultaneous selected owners: fourteen. This is a proved input-mass bound, not a stronger Euler cutoff. In particular the nonsquare c11 join at Q544 remains above one billion projected pairs at K136.
