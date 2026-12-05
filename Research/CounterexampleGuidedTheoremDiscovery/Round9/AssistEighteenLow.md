# Assisted f18:g6 — bounded compulsory-pivot search

Only the open exact second exponent `g=6` was targeted. Scope: odd perfect `N <= 10^2400`, exact `v_7(N)=24`, `19 ∤ N`, exact `v_31280679788951(N)=18`, and exact `v_1459180622460730357595416187071631(N)=6`. No forest or donor hints were used for compulsory factoring; the [scout](AssistEighteenLowScout.py) computes each cyclotomic component from the exact rows, intersects it with the compulsory divisor, strips prime hints, and reconstructs each exact forced-prime domain using the frozen enumerator.

The [discovery receipt](AssistEighteenLowScout.json) records all eight bounded ECM attempts. The Φ19 and Φ7 compulsory residuals were composite at 697 and 633 bits respectively. Four workers per component were each requested 200 curves at `B1=180000`, with a hard 45-second limit per worker. All eight timed out without returning a new prime label; the requested curve count is not a completed-curve count. Separate bounded GMP-ECM `-pm1`/`-pp1` tests at `B1=1000000` returned only the original residuals. Neither experiment establishes that no additional useful factor exists.

The narrowest already-known forced axis remains `2551` with 99 compatible heights and strict bare tail at 448; `129641` has 100 heights and tail 299. Neither was selected for broad forest repetition. Existing single-target return bounds did not close the unsplit branch (input floors 691 and 628, against 2400). No certificate or coverage gain is claimed. The search stopped at its specified probe budget.

Re-run discovery with a fresh permitted output name:

```powershell
$d='Research/CounterexampleGuidedTheoremDiscovery/Round9'
python -B "$d/AssistEighteenLowScout.py" 6 --out "$d/AssistEighteenLowScoutRetry.json" --workers 4 --seconds 45 --b1 180000 --curves 200
```
