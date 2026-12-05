# Exact tertiary cuts below h60's three final secondary heights

The [checker](Tertiary60.py) starts from the original h60 seed with `v_854308671269=2` and compulsory `Q=40043070799` at one of the three exact heights from the [verified predecessor](Tight60.md). Each tertiary owner is checked for primality and exact unpaid divisibility; the full compatible exponent spectra come from the same exact split theorem as the parent packet.

| Exact `v_Q` | Compulsory tertiary prime | Size of exact split | Additional excluded heights | Remaining |
|---:|---:|---:|---|---|
| 2 | `3531409562053` | 23 | `1,5,9,13,17,20,21,22,24,25,26,28,29,30` | `2,4,6,8,10,12,14,16,18` |
| 4 | `1973499616798736848621` | 13 | `10,12,14,16,17` | `1,2,4,5,6,8,9,13` |
| 8 | `3531409562053` | 19 | `1,5,9,13,14,16,17,18,20,21,22,24,25` | `2,4,6,8,10,12` |

Cuts use exact rational abundance by Euler placement, compulsory owner reserve, or strict three-target pricing with empty linear-return coordinates where relevant. Every new booked factor is checked as prime and tested against its exact sigma output, not promoted from a probable-prime flag. The script can also authenticate `45680782032831108670831`, the large factor of `σ(3531409562053²)`, with a small exact Pocklington witness; this does not close any tertiary height-two branch in this packet. Incomplete factorizations are not promoted.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Tertiary60.py --accepted
```

Six more disjoint tertiary cuts replay with [Tertiary60Carrier.py](Tertiary60Carrier.py) `--check`: Q4 excludes tertiary `{6,8}` and Q8 excludes tertiary `{4,8,10,12}` by exhausting free/named/interior roles and completing every exterior compulsory carrier. The exact residuals after both packets are Q2 `{2,4,6,8,10,12,14,16,18}`, Q4 `{1,2,4,5,9,13}`, and Q8 `{2,6}`. All three secondary heights remain open; these 38 disjoint cuts do not remove a whole secondary height or original second cell.
