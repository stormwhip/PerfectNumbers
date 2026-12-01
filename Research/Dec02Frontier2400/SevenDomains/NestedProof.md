# Short-parent nested residual refinement (`42,2,66`)

The [cell packets](MoreForests.md) leave three exponents at the compulsory parent pivot `475384700124973`: `h=1,12,16`. The [nested packet](Nested66Latest.json.gz) splits all three exact cells again, this time on the certified compulsory prime `441019876741`. The target `h=1` is Euler-fixed; for `h=12,16` both ordinary and Euler positions of this new pivot are tested.

| First exponent `h` | Raw size tail for the second exponent | Arithmetic rejections below tail | Strict forest subcells | Remaining second exponents |
|---:|---:|---:|---:|---|
| 1 | 126 | 105 | 15 | 2, 6, 10, 12, 16 |
| 12 | 98 | 72 | 17 | 1, 2, 6, 10, 12, 16, 28, 30 |
| 16 | 88 | 66 | 20 | 10 |

The verifier independently authenticates the child pivot, computes its exact incoming multiplicity, enumerates every pre-tail exponent including all allowed Euler placements, and rejects only explicit row, capacity, abundancy or mass conflicts or verified strict lower bounds. Remaining leaves are not assigned any closure. The 52 nested forest exclusions are **not** 52 newly closed top-level cells: the parent and all three listed top-level cells remain open.

```powershell
python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/ShortSplit.py --verify --name Nested66Latest.json.gz
```

A separate [support split](Support66Euler.json.gz) for `h=1` enumerates all eight presence masks for `11,13,17`. Four masks with at least two present are excluded by exact abundance, and the `11`-only mask by a strict forest. Three masks remain. Run `python -I -S -B -X int_max_str_digits=0 Research/Dec02Frontier2400/SevenDomains/SupportSplit.py --verify --name Support66Euler.json.gz` using [the support verifier](SupportSplit.py). This overlaps the `h=1` domain at a different partition and gives no additional top-level count.

Only the listed nested certificate (SHA-256 `466b5b7f9fa2a7d612dd9898c956660b7b42272798bf09dc348455bbdd649ee0`) and [ShortSplit.py](ShortSplit.py), plus the already-published domain and forest runtime, are required. Discovery scripts and PARI/ECM are unnecessary for replay.
