# h72 primary owner height two: placement cuts, OPEN

[H72V6Roles.py](H72V6Roles.py) with argument `2` authenticates the h72 fixed state with `854308671269²`: its exact new sigma `729843305806258614741631` factors as `7 · 646981 · 4024507 · 40043070799`. The [discovery record](https://factordb.com/index.php?id=1100000000966466781) is not required for replay; the verifier checks the product and each prime independently. The exact three receiver gaps are `(11,71,1)`.

The exact price excludes named and nonlinear Euler, and the exact named-emitter price excludes every **exterior unnamed linear Euler with a named ordinary emitter**. The remaining analytic envelopes are:

| Linear placement | Unresolved after these cuts |
|---|---:|
| Free anonymous exterior ordinary emitter | 12,795 compatible return pairs at 133 Euler coordinates (1,377 passed the individual limits) |
| Anonymous exterior ordinary emitter in the `Φ13(T)` block | 240,966 pairs at 870 coordinates |
| Anonymous exterior ordinary emitter in the `Φ73(130027)` block | 205,596 pairs at 735 coordinates |
| Interior Euler in `Φ13(T)` | 90 windows after 13 short progressions eliminated |
| Interior Euler in `Φ73(130027)` | 12 windows after 8 short progressions eliminated |

Both exterior carrier calculations retain the other block and its own odd top-up; the weaker screen holding out both blocks would leave 296,829 pairs. The interior verifier records the 102 unresolved windows by SHA-256 `ea0e1a0326d3c6258c3c4e6288c9cf4f86596ccbf98c24fd62f0417d571df45c`. These are necessary-condition envelopes, not possible-solution certificates.

## Bounded interior refinement

The [interior verifier](H72V4Interior.py) rounds each side to its actual arithmetic-progression endpoints, then recomputes the opposite side by `q·c=Z`. Four rounds eliminate 8 positive windows for `Φ13(T)` and 5 for `Φ73(130027)` before any divisions. It then scans only the shorter progression where it has at most 5,000 terms, requiring valuation one in `Z` and the exact Euler target returns. The 15 selected windows (7,076 total divisions) all fail. The strengthened interior complement is **87 + 8 = 95** windows, with SHA-256 `492d9970d436363e3012a3297d6778eeafd2de3ccd12a87a6d3b01f22fe72977`. Exterior counts above are unchanged.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V4Interior.py --h72-v2
```

The exact h72 primary-height complement remains `{2}` and h72 is **OPEN**. No whole-cell binder is claimed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V6Roles.py 2
```
