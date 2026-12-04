# Whole second cell `(f,h)=(12,58)` excluded

The [final checker](Close58.py) and [cold receipt](Close58Receipt.json) bind all prior staged exclusions under the canonical exact `19^30·T^12·130027^58` seed and `N ≤ 10^2400`. All 27 compatible primary heights are covered. The [staged reductions](Cut58Now.md) describe the move to primary height 2 and the early mandatory-owner cuts. The two other surviving secondary heights were excluded in the [Q8 closure](Cut58Q8.py) and [Q4 closure](Cut58Q4.py).

On the final nested path, the exact compulsory exponents are split on these prime owners in order:

| Owner | Exact compatible spectrum size | Last height delegated |
|---|---:|---:|
| `854308671269` | 27 | 2 |
| `40043070799` | 19 | 2 |
| `3531409562053` | 23 | 2 |
| `45680782032831108670831` | 8 | 2 |
| `1783745703410531807773` | 12 | 2 |
| `19367587416434482156091707` | 6 | none |

The [late fourth/fifth checker](Part58Last.py) exhausts the siblings on that path. Fourth height 6 uses the fourth prime as a live receiver and the verified factor `99961`; both types of linear Euler return and all compulsory carriers become empty. For the last fifth square, its exact sigma is fully factored and authenticated before adding the sixth fixed row. Five of six sixth heights force rational abundancy above 2; height 10 has no free, named, or interior role and all three exterior carrier projections contain zero pairs. The coefficients, Pocklington and ECPP chains are all checked offline; the local discovery tools are not replay dependencies.

Replay the 22 commands in `prior_required` in the [cold receipt](Close58Receipt.json), in order, then run:

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Close58.py --check
```

Use that same isolated interpreter invocation for each staged command. The final checker verifies the exact complement sets and the last six leaves; it does not rerun earlier stages itself. Final result `closed:true`, `whole_closed:true`, `remaining:[]` applies only to `(12,58)`. It does not close h60 or the full f12 domain.
