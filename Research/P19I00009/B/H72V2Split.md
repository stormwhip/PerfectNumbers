# h72 primary height two: compulsory split on 40043070799

[H72V2Split.py](H72V2Split.py) reuses the [authenticated parent](H72V2Roles.md), checks that `Q=40043070799` is a certified prime in the unmet demand with multiplicity one, and regenerates the full affordable exact spectrum using the exact state and divisibility constraints. The compatible heights are all even integers from 2 through 32, inclusive.

| Exact Q height | Bounded result |
|---:|---|
| 32 | Price routine returns `None`: unresolved by this replay |
| 30 | Excluded; decimal floors 2853 and 2648 |
| 28 | Excluded; decimal floors 2831 and 2627 |

The three-target verifier pays named ordinary rows and separately caps the Euler alternatives. The proof checks both price bounds strictly against `10^2400`; the displayed decimal floors are only summaries. No new factorization of a child sigma is required. Heights 2 through 26 were not run. This leaves exact secondary complement `{2,4,…,26,32}`; primary height 2 and the whole h72 cell remain **OPEN**.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2Split.py
```
