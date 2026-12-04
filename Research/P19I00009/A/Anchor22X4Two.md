# Anchor 22 / `47^4`: one exact owner-height exclusion

The [two-height verifier](Anchor22X4Two.py) reconstructs the original five exact rows for `(22,47,4)` inside h6. It derives the compulsory owner `14621 | σ(47^4) = 11·31·14621`, and independently verifies the local abundance conditions `v₃(N)=2` and `5,7,17,23,29 ∤ N`, allowing every potential Euler location in each minimum. Stock V22 reconstructs the entire raw live owner domain under these conditions, but the bounded producer prices **only** owner valuations 1 and 2.

| `v14621` | Complete owner output | Two price floors | Result |
|---|---|---|---|
| 1 | `2·3·2437` | 2511 / 2511 | excluded; Euler fixed at 14621 |
| 2 | `13·16445251` | 2541 / 2136 | open; generic linear price insufficient |

All displayed factors are proven prime by the existing deterministic registry. The raw live owner domain has 33 valuations; after this check valuation 1 is excluded and 32 remain in this particular partition (31 not priced by this pass). **The original `(22,47,4)` tuple, f2/h6, and the shard remain open.** No other secondary exponent was searched.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/A/Anchor22X4Two.py
```
