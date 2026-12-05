# f12/h54: standalone exact whole-cell composition

The [standalone checker](Close54.py) concerns only the inherited `(v19,vT,v130027)=(30,12,54)` cell with `N≤10^2400`. It replays the [20-leaf exact predecessor](H54Tight.py) and requires exactly `(L,M)=(2,2)` to remain. It then replays the [last ten leaves](H54Final.py), checks all three spectra and monotone raw affordability tails, and asserts that the 30 exact leaves are disjoint and exhaustive.

| Mandatory owner | Exact retained heights | First unaffordable raw height |
|---|---|---:|
| `L=1533581097468486062252155831669` | `1,2,4,5,6,8,9,10,12,13,14` | 31 |
| `M=829663883279532668722402777` at `L=2` | `1,2,4,5,6,8,9,10,12,13,14` | 31 |
| `J=2813260046548592054157355597` at `L=M=2` | `1,2,4,5,6,8,9,10,12,13` | 28 |

For the last split, the checker authenticates exact `σ(M²)=3·7²·73·17791·1281604243678043611·J`, authenticates `J` by the local [ECPP chain](H54FinalPrimes.json), and independently verifies unpaid valuation one. The last composite remainder was split by local single-thread GMP-ECM, not a network solver: `P−1` with `B1=50000` did not split it; in the subsequent 20-curve cap with `B1=15000`, curve six (`sigma=1075323479`) found the 19-digit factor in step 2. The trial had a 16-second hard cap and stopped on the factor; no discovery code or log is needed by the replay.

At `J=1,5,9`, Euler is fixed and the exact ordinary price is strictly over budget (decimal floors `2570,2896,3230`). At `J=13`, known odd unpaid valuations with Euler already fixed give a strict input-size reserve. At even `J=4,6,8,10,12`, all linear roles are empty after the exact named/nonlinear price check. At `J=2` no interior, named or free role survives, nor any `Φ55(130027)` or `Φ3(J)` carrier: only `Φ13(T)` gives 16762 return pairs merging to 479 envelopes. A complete carrier replay visits 578 order shapes and 3010 CRT classes, with zero survivors.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/Close54.py --check
```
