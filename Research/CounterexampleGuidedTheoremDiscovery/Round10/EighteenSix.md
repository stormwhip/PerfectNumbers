# Assisted f18:g6: a 22-child exact cut, not a completed second

Scope: odd perfect `N ≤ 10^2400`, exact `v_7(N)=24`, `19∤N`, exact `v_31280679788951(N)=18`, and exact `v_1459180622460730357595416187071631(N)=6`.

[Cold arithmetic replay](EighteenSixReturn.py) authenticates the second pivot with the frozen Round4 ECPP, proves `129641 | σ(P^6)` by exact arithmetic, and reconstructs its 100 compatible third heights and strict bare tail at 299. The [receipt](EighteenSixReturnReceipt.json) excludes **22 exact third heights**:

- **Abundancy (9):** `9,21,29,49,65,69,109,129,149`.
- **Third-target return deficit (13):** `81,85,93,97,101,105,113,117,121,133,137,141,145`.

Each abundancy cut uses the fixed prefix and exact-divisibility-supported lower exponents. The same minima may forbid another local companion prime, whenever including it makes the product strictly overabundant. The return-price dynamic program computes the exact adic deficit for each target, prices ordinary and Euler sources by the least permitted Hensel-lifted exact-order residue, and allows shared/repeated source bases as a relaxation. It charges at most one external Euler source (none if the fixed prefix already occupies that role). A returning source's true length is divisible by its order; the priced power therefore lower-bounds that distinct input's size. The cheapest product on every closed return branch already strictly exceeds the size cap. The first and second return targets were also evaluated, but did not add a closure. **78 exact heights remain; no whole second, first, key, or shard is claimed.** Do not combine these third-height exclusions with an incompatible third pivot.

[Stage driver](EighteenSixStage.py) also attempted the 633-bit residual of `Φ7(P)` after stripping the certified factors `43·71·129641`. Four ECM parametrizations at `B1=550000, B2=6500000000` logged 75 completed stage-two passes under 100 seconds per worker and produced no divisor ([receipt](EighteenSixStageReceipt.json)). The initial `p-1`/`p+1` invocations had incompatible CLI flags and did no work; the [corrected attempts](EighteenSixStageSmoothReceipt.json) completed both stages at `B1=7000000, B2=22000000000` and returned no split. These are bounded failures, not evidence of an absent factor.

```powershell
python -I -S -B Research/CounterexampleGuidedTheoremDiscovery/Round10/EighteenSixReturn.py
```
