# Bounded `(19,30): f=2, h=6` Euler-anchor route

**OPEN; no second-cell or first-fiber accounting change.** This is only the exact route with `43534329360652033¹` and `43²` in addition to the original three exact rows. The [cold verifier](Check.py) checks that `43` and `43534329360652033` are prime and have exact valuation one in the original second-pivot output. Those output valuations do not assert their valuations in `N`: the two exact exponents are this packet's explicit branch assumptions. Fixing the odd anchor exponent assigns the unique Euler slot, so downstream forced bases have even exponents.

The [exact proof tree](Dominant.tree.gz), with the [offline prime registry](RouteRegistry.json), validates **8,268 closed and 666 open leaves**. The engine was limited to 9,000 nodes; 594 of the open leaves have `11657²` and leave both `1932209` and `966409` unassigned. Accounting is local only: the old path with the same two exact exponents also carried branch-specific bans, so its 2,512 open leaves are not canonically replaced by these 666.

```sh
python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/Root1930/F2H6/Check.py
```
