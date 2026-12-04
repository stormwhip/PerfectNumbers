# h70: exact refinements under owner heights 12 and 10

Scope: original exact h70 cell with `v_854308671269=12` or `10`. Together with the [prior six-height complement](H70Even.md), the whole h70 cell remains OPEN and its projection onto the primary owner height remains `{2,4,6,8,10,12}`. This packet changes only the internal exact subcovers of heights 10 and 12.

Both unsplit analytic preflights exceeded the 85-second exploratory limit. Instead [H70Lower.py](H70Lower.py) independently authenticates a forced owner in each branch (exact divisibility of unmet output) and uses the full exact height spectrum. The [receipt](Packets/H70Lower.json) records exact splits and strict cut leaves; `--replay` reconstructs each without discovery logs. The largest height of each split fails exact odd completion. Other accepted heights fail the strict ordinary-input price when the Euler row is already fixed, or all distinct Euler placements using the full [analytic receipt screen](H70Even.py). Discovery timeouts have no exclusion credit.

| Primary height | Forced owner | Excluded exact heights | Exact remaining heights |
|---:|---:|---|---|
| 12 | 25745632823 | 16, 18, 20, 22 | **2, 4, 6, 8, 10, 12, 14** |
| 10 | 17970716453 | 13, 17, 18, 20, 21, 22, 24, 25 | **1, 2, 4, 5, 6, 8, 9, 10, 12, 14, 16** |

The table is the original split packet's complement. The subsequent [exact height 14 packet](H70Child14.md) and [three-target height 12 binder](H70Child12Roles.md) reduce primary height 12 to **2, 4, 6, 8, 10**. Neither the primary height 12 nor h70 is closed.

Replay:

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H70Lower.py --replay
```
