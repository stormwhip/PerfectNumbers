# f12/h66: six further exact mandatory-owner cuts

The [follow-up checker](H66Next.py) reconstructs the same inherited f12/h66 root and exact spectrum from the [prior stage](H66Stage.py). It screens six previously unclosed heights of `P=854308671269`, with the same mandatory-owner hints and frozen registry; no new factor, network lookup, or total replay is required.

| Height | Result | Decimal floor |
|---:|---|---:|
| 17 | Fixed Euler; ordinary price strictly above bound | 3054 |
| 18 | Named/nonlinear strict price; 0 interior, 0 exterior windows | 2996 |
| 20 | Named/nonlinear strict price; 0 interior, 0 exterior windows | 3137 |
| 21 | Fixed Euler; ordinary price strictly above bound | 3173 |
| 22 | Named/nonlinear strict price; 0 interior, 0 exterior windows | 3142 |
| 24 | Named/nonlinear strict price; 0 interior, 0 exterior windows | 3289 |

The first six-branch run exited zero before the 110 s single-process cap. These cuts are disjoint from the seven prior cuts. The original h66 cell remains open at precisely **11 uncovered heights**: `2,4,5,6,8,9,10,12,13,14,16`.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H66Next.py
```
