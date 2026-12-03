# h72 primary 2: exact secondary 6 closed

[H72V2Child6Roles.py](H72V2Child6Roles.py) rebuilds the exact h72 primary-height-2 state on the [compulsory split](H72V2Split.md) at `Q=40043070799`, selecting `v_Q=6`. The [source verifier](H72V2Child6.md) checks the entire sigma factorization offline, including the Pocklington witness. All placement calls receive that same authenticated state; no conclusion from a different height is assumed. The shared three-target price setup verifies the strict exclusion of named/nonlinear Euler.

| Unnamed linear placement | Exact result |
|---|---:|
| Exterior, named ordinary emitter | Zero surviving coordinates |
| Exterior, genuinely free ordinary emitter | 444 Euler coordinates pass the initial caps; zero survive paired budgets |
| Exterior, anonymous ordinary emitter dividing fixed demand | Holding both blocks out leaves 12,469 pairs; holding out just the actual carrier leaves zero pairs for either block |
| Interior | 1,098 price coordinates per block; zero positive reciprocal CRT windows, without division scans |

All Euler roles are exhausted, so **secondary height 6 is excluded**. This proof alone does not exclude primary height 2 or the h72 cell.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Child6Roles.py
```
