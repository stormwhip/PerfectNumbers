# Whole second cell `(f,h)=(12,60)` excluded

The [final binder](Close60.py) checks the remaining fourth/fifth owner paths and binds the exact staged complements for `19^30·T^12·130027^60`, `N ≤ 10^2400`. Replay the 15 commands in `prior_required` in the [cold receipt](Close60Receipt.json) in order, then run the binder with `--check`, always under `python -I -S -B -X int_max_str_digits=0`.

The [deep replay](Part60Deep.py) verifies four of the five tertiary cases left by the h60 quadratic-window checks: `(Q,R)` heights `(4,2)`, `(2,4)`, `(2,6)`, and `(2,8)`. It authenticates the same compulsory prime divisors used in the h58 closure, but recalculates all height spectra, deficits, prices and projections at the actual h60 root; no h58 closure is imported. The remaining `(2,2)` has eight fourth-owner heights. For the last fourth height 2, the fifth owner `1783745703410531807773` has eleven possible heights. At height 2, the hard final proof uses the three receiver targets `T,S,P`: the free, named and interior cases are empty, the initial exterior pair groups are `[105976,51240,11]`, and all CRT windows close, with `[2402,1698,0]` checks on the three blocks. No sixth-owner split is needed here.

The result `whole_closed:true` and `remaining:[]` applies exactly to `(12,60)`, not the whole f12 frontier.
