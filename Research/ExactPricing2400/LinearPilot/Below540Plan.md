# Planning below `10^540`: exact census, projected arithmetic only

[Below540Plan.py](Below540Plan.py) computes exact integer interval inventories with the split-floor correction, separately checks the historical C census, and caps planning at −1 so it does not allocate CRT lists. It pins the [Q540 reference](Budget144Q540Power.json) and projects unchecked y-oriented intervals only. All counts below are **projections**, not closed windows. A lower threshold still requires its own mass proof and exact arithmetic.

| Threshold Q | Mass budget | A keys | C keys / raw odd fallbacks | Largest full projection | Largest gap projection | Total gap projection |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `10^540` | `10^144` | 9 | 0 / 0 | 7,849,447 | 0 | 0 |
| `5·10^539` | `10^144` | 10 | 0 / 0 | 22,353,061 | 16,080,445 | 21,014,340 |
| `3·10^539` | `10^144` | 10 | 0 / 0 | 57,024,268 | 50,751,652 | 61,199,269 |
| `2·10^539` | `10^144` | 10 | 0 / 0 | 119,920,573 | 113,647,958 | 130,097,743 |
| `10^539` | `10^144` | 10 | 0 / 0 | 427,348,342 | 421,075,726 | 452,717,387 |
| `10^539` | `10^145` | 9 | 0 / 0 | 39,340,588 | 31,491,140 | 31,641,530 |
| `5·10^538` | `10^145` | 11 | 0 / 0 | 63,908,999 | 56,059,551 | 72,396,874 |
| `3·10^538` | `10^145` | 11 | 0 / 0 | 91,381,066 | 83,531,619 | 134,656,097 |
| `2·10^538` | `10^145` | 11 | 0 / 0 | 121,372,459 | 113,647,958 | 227,665,331 |
| `10^538` | `10^145` | 11 | 0 / 0 | 427,348,342 | 421,075,726 | 611,192,896 |
| `10^538` | `10^146` | 10 | 0 / 0 | 197,170,166 | 189,320,719 | 190,117,039 |

At `5·10^539,K144`, c11 extends from `1159303256483310129154` to `4131287140547607981828` and c7 from `1549195909781778707` to `2516676180291056412`. At `10^539,K145`, c11 is entirely inherited and the largest new range, c7, ends at `7764372123702149620`. The 100m per-gap projected gate separates these affordable candidates from `10^539,K144`.

The squarefree c7 source is uniquely `(h,d)=(10,11)` in these inexpensive bands. Its order lower bound on `r` dominates the mass inequality `L·Q·K·R_C·A≤B r^4` until roughly `K=9.68·10^155` at Q539, or `3.85·10^156` at Q538. Raising K from `10^146` to `10^148` does not shrink this c7 interval. At Q538, increasing the per-list cap from 16m to 20m would add prime 337 to the second c7 primary group: the exact planned list has 17,547,264 residues. For the interval `[7764372123702149621,38914041855309895280]` after a completed Q539 replay, projected c7 pairs fall from 157,829,578 to 22,480,177. This is a planning option only and uses more memory, not a proof or a proposed relaxation of the pair cap.
