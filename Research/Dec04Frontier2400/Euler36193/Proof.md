# Conditional Euler exponent 193 at two (3,6) heights

Scope: `N≤10^2400` and canonical exact rows `(3,6),(1093,2),(398581,h),(q,193)`, with `h=102,108` and canonical bans `7,11,13,19,31`. This packet does not address other exponents, either whole height branch, or the key.

The [census](Census.py) reproduces the stock setup for exact Euler slices: the ordinary price and Hensel-return bound give finite base cutoffs 4553 and 1350. It checks the frozen historical dependency hashes and reproduces empty control slices 197 and 209, then applies exact primality, banned emission, fixed-row oversupply, and strict size and scalar supply tests. The independent Fermat-prime 17 scalar is used only when the fixed rows emit no 17; the strict bound is `X·17^193·103^(16·193)`. The inherited Fermat cap for base 5 is 193 at h102, so `q=5` **remains** in that residual. It excludes the h108 case, where the cap is 165.

| h | Finite census before prices | New scalar | Inherited q=5 | Candidate trees |
|---:|---:|---:|---:|---:|
| 102 | 82 | 50 | 0 | 32 |
| 108 | 55 | 31 | 1 | 23 |

The exact [census lists](Census.json) distinguish these classes. The isolated [stock replay](Replay.py) requires all **55** disjoint exact trees (`32+23`); a producer run alone is never counted. The [cold receipt](Receipt.jsonl) records zero residual at either height (strict replay exit 0 in 320.054 seconds). The offline registry contains 27 certified ECPP subjects, up to 252 decimal digits. Donor factors are only discovery hints, and stock V22 certifies all necessary arithmetic and primality. In particular the [h102 q=5 certificate](Certificates/H102A193Q5.v22) uses 358 closed leaves, including 34 forests: it proves the boundary case without applying the historical cap at equality.

The separate [composition](ComposeCap.py) is opt-in. It passed cold in 758.502 seconds and atomically published the [conditional cap receipt](Cap181.json), giving **α≤181 at both heights**. It requires the earlier mixed stock/independent cap of 193, then closes exactly 193 at both heights using this packet. The already checked 189 and 185 slices allow the recurrence to continue to 181, where it stops. The historical arithmetic reduction above 225 is inherited as disclosed in the earlier composition, rather than replayed here. The new packet is disjoint from all earlier exponent levels.
