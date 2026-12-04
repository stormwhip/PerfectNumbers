# Exact partial cover for `(f,h)=(12,32)`

For seed `19^30·T^12·130027^32` and bound `N ≤ 10^2400`, the replay first authenticates the complete `Φ₁₁(130027)` factorization and derives the compulsory exponent spectrum of `Q=1533581097468486062252155831669`. This is a new exact cover, independent of the older six partial primary-only probes. It uses verified prime factors even when other cofactors are left composite or unfactored.

Run the following commands in order with `python -I -S -B -X int_max_str_digits=0`, retaining assertions:

| Checker | Exact cumulative scope |
| --- | --- |
| [Part32Upper.py](Part32Upper.py) `--check` | 11 of 14 `Q` heights are excluded, leaving `[2,4,6]`. |
| [Part32V.py](Part32V.py) `--check` | Under `Q²`, the compulsory `V=829663883279532668722402777` is reduced from 14 heights to `[2,6]`. The entire `V¹` fixed-Euler side includes a 19-height final split on `P=854308671269`. |
| [Part32W1.py](Part32W1.py) `--check` | Under `Q² V²`, `W¹` for `W=2813260046548592054157355597` is excluded by all 12 heights of the alternate owner `39165545768153953831`. |
| [Close32W2.py](Close32W2.py) `--check` | Under `Q² V²`, `W²` and `W⁴` are excluded. The former uses two further exact compulsory axes of sizes 7 and 9. |
| [Close32V2.py](Close32V2.py) `--check` | Under `Q² V²`, the remaining 10 `W` heights are all excluded. This leaves only `V=6` under `Q²`. |
| [Close32Q2.py](Close32Q2.py) `--check` | The complete, independently authenticated `σ(V⁶)` removes the last tertiary case under `Q²`. Both carrier blocks have zero pairs. |

The [PaidBank.py](PaidBank.py) variant tightens anonymous rebate search by first reserving the least compatible increments of named compulsory factors and ordinary parity top-ups of other disjoint cofactor blocks. The bound allows the single Euler prime to be named or anonymous. Split enumeration, role pricing and CRT checks are performed again by the checkers; timeouts and nonempty windows are never exclusions.

The whole cell remains open. The exact root remainder is `Q=[4,6]`. These roots are accounted for only to the extent certified by additional subaxis receipts.
