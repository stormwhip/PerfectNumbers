# h60: fourteen exact secondary cuts under the sole primary height 2

[Part60V2.py](Part60V2.py) recomputes the exact demand under `19^30,T^12,130027^60,854308671269^2`, identifies the compulsory secondary owner `Q=40043070799`, and checks the full exact split `2,4,…,38`.

- `v_Q=10,12,14,18,20,22`: strict `(T,130027,854308671269)` price plus complete exterior role projections; every carrier reports a complete empty result.
- `v_Q=24,26,28,30,32,34,36,38`: strict ordinary/named/nonlinear and linear-window prices, or strict compulsory-owner reserve, with no exterior residue requiring a carrier scan.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Part60V2.py --check
```

The exact secondary complement under `v_P=2` is **`{2,4,6,8,16}`**. Against the independently replayed [P4 continuation](Close60V4.md) and its ancestors, this is also the only surviving primary branch. The whole h60 cell remains open.
