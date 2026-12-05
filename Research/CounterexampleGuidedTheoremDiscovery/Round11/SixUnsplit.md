# Unsplit f18:g6 conditional third heights

Scope: odd perfect `N≤10^2400`, `7^24∥N`, `19∤N`, `v_31280679788951(N)=18`, `v_1459180622460730357595416187071631(N)=6`. The [inherited bounded receipt](../Round10/EighteenSixBoundedReceipt.json) had unsplit third heights `h=v_129641(N)∈{2,46,60,72}`. Nested inherited paths are outside this report.

## Whole third-height exclusion

The [h60 packet](SixUnsplitSixtyPacket.json) and [receipt](SixUnsplitSixtyReceipt.json) verify a whole direct `h=60` forest with the unchanged [standard verifier](../Round7/AutoAbsence.py). Both integer recurrences agree at a strict floor of 2402. The packet uses exactly 449 ECPP subjects and reproduced under isolated replay in 8.02 s. The final direct hints were 1745/2060/2402/2359 on `h=2/46/60/72`; only `h=60` became strict.

## Finite local arithmetic and factoring controls

The [isolated arithmetic replay](SixUnsplitLocal.py) authenticates the exact prefix and each forced pivot and checks local strict abundancy using small compulsory labels. These fourth-height removals are not whole-third closures.

| Third `h` | Fourth pivot | Exact original → remaining | Bare tail | Local excluded fourth exponents |
|---:|---:|---|---:|---|
| 2 | 84456877 | 68 → 63 | 192 | 5,29,41,65,77 |
| 46 | 1223 | 56 → 56 | 344 | none |
| 60 | 1379089 | 50 → 50 | 150 | none; direct packet instead |
| 72 | 2551 | 51 → 47 | 234 | 14,50,74,104 |

The [bounded mandatory trials](SixUnsplitFactor.py) tested the 772/988/1215-bit fixed output remainders on `h=46/60/72`: GMP-ECM `B1=140000` capped at 85 s per remainder and independent local GP `factor()` capped at 70 s. All six trials timed out without a proper divisor; this is not a roughness bound. On `h=2`, the fixed output is already fully labeled, `σ(129641²)=199·84456877`. No further whole closure is inferred from these misses.

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery'
python -I -S -B "$d/Round11/SixUnsplitLocal.py"
python -I -S -B "$d/Round7/AutoAbsence.py" "$d/Round11/SixUnsplitSixtyPacket.json"
```
