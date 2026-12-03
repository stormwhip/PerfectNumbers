# Exact exponent 177 at canonical (3,6) heights 102 and 108

Scope: `N≤10^2400` with canonical exact rows `(3,6),(1093,2),(398581,h),(q,177)` and bans `7,11,13,19,31`. The [previous composed cap](../Euler36181/CapIndependent177.json) bounds `α≤177` at these two exact heights. It does not resolve either whole height or key.

The [exact census](Census.py) uses finite integer Hensel and ordinary-price cutoff tests, independently authenticates prior census data, and reproduces clean empty 197 and 209 controls. Its [output](Census.json) lists every admitted base by disposition:

| Height | Cutoff | Bases admitted before scalar prices | Scalar | Historical q=5 | Exact residual before proofs |
|---:|---:|---:|---:|---:|---:|
| 102 | 9836 | 146 | 89 | 0 | 57 |
| 108 | 2610 | 95 | 49 | 1 | 45 |

The h108 q=5 exclusion is historical (height cap 165); it is not counted as either stock or new independent work. The historical h102 cap 193 does not remove exponent 177. The [stock replay](Replay.py) explicitly omits the separate guard in `--except-q5` mode and verifies each in-scope stock tree and ECPP subject. Only verified receipts count, never producer success. The stock registry certifies 34 ECPP subjects up to 237 decimal digits; every non-q5 stock certificate has one closed terminal.

## Independent h102 q=5 guard

At exponent 177, the length is 178 and the odd cyclotomic factors are `Φ89(5)` and `Φ178(5)`. The [independent guard](GuardedQ5.py) certifies forced primes `231669654363683130095909` and `12094715786677995586454978647` in the output, with offline [ECPP certificates](Q5Registry.json). Both are quadratic residues mod 398581, so the quadratic-nonresidue test from the 181 proof does not apply. Instead the guard checks exact orders 9490 and 66430 (including every prime divisor of each order); the half-order powers are both `−1`. Both primes have even order at 398581 and are 4 and 2 mod 5, respectively, so neither emits to either target for any even exponent.

The same generic joint-tariff argument as the [181 guard](../Euler36181/Proof.md) is rechecked on the new exact seed, with deficits `(177,101)`. The Hensel loop checks at most the affordable lifts and exhausts the possible odd translates below the deficient-rate envelope. The [guard receipt](Q5Receipt.json) shows 3,032 ordered root classes and no underpriced translates. Combining the tariff with both forced squares gives `X·5^(4·177)·398581^(2·101)·r1²·r2²≥10^2432`, impossible under the bound. This is not a stock V22 elimination.

The low-base stock baseline initially hit its 18,000-node limit without resolving h102 q=29 or h108 q=73. Donor-supported stock verification then closed both in one terminal each. The three high-base checks h102 q=2557/2593 and h108 q=2017 likewise each close in one stock terminal. These checks are not an extrapolation to adjacent bases. The cold [five-cell receipt](ScoutReceipt.jsonl) is reproducible with `--scout`; it deliberately makes no completeness claim. The strict [101-cell stock receipt](ReceiptExceptQ5.jsonl) verifies 56 h102 cells and 45 h108 cells: 72 `joint-cyclo`, 26 `price`, and 3 `size` terminals. Its sole stock residual is h102 q=5. The [composition](ComposeCap.py) additionally requires the separate q5 guard and cold replay of the complete inherited cap. Its isolated `--write` run passed in 1,670.025 seconds and published [α≤173 at both heights](CapIndependent173.json). The archive reduction above 225 remains inherited as stated in the prior cap chain. This result does not close either height branch or the key.
