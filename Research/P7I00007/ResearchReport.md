# Canonical (7,18) / P7_I00007: partial research checkpoint

**Ten full first fibers h=2,4,6,12,22,36,40,42,46,58 are excluded. The key and its singleton shard remain OPEN.** The verified first-axis complement is **28, 30**. The [h22 packet union](H22Audit/Union.py) eliminates its exact complement; [h36](H36Next/Proof.md) closes by a common mixed forest, and [h42](H42Next/Proof.md) by a mixed forest plus a parity surcharge. See the [live checkpoint](Frontier.json) for the next exact tasks. New whole-fiber endgames: [h2](H2Next/Proof.md), [h4](H4Next/Proof.md), [h6](H6Next/Proof.md), and [h40](HighNext/Proof40.md). The low-axis and Euler tables in the historical sections below are intermediate, not the final complement. At h=12 the [new exact tree](H12Next/Proof.md) covers all 142 previously retained triples. At h=46 the [three-root mixed input/output forest](H46Next/Proof.md) and its [standalone audit](H46Audit/Proof.md) cover all nine entering Euler windows. The tables below document the *earlier* partial cuts for those two fibers, superseded by their complete exclusions.

## Exactly what was fixed

Main `36722a75b2e8566fa4fb1dd1658811d30315a7e8`, canonical order `(19,7,11,31,13,3,5,17)`, odd perfect N, `N ≤ 10^2400`, `7^18 || N` and `19∤N`. The [frontier](../../StudyDec02/Key11x6/OpenFrontier.json) maps this key to this one shard and back. At this baseline 3040 of 3072 shards were closed; **neither count changes**. The root has `σ(7^18)=419P`, `P=4534166740403`, both prime, and `h=v_P(N)` exact. [Historical replay](../Dec04Frontier2400/LowKeys/Replay.py) independently enumerates the arithmetic-live domain (44; first raw oversize exponent 189), replays 30 old forest exclusions plus h=8,66, and confirms the 12 initial survivors. This packet increases 32 complete first-fiber exclusions to 42, without any shard closure.

## Why h=58 closes

The [stand-alone audit](CheckForest.py) starts at the exact prefix and reconstructs the seven possible Euler returns `i=v_P(q+1)=51,…,57` and `v_q(N)=1`. Let `X=7^18 P^58`, `σ(P^58)=sat·A`, `sat=1657512883366138664291`; no squarefreeness assumption on the 713-digit composite A. Any ordinary supplier of q must have its base squared dividing A: its σ exceeds q, and insufficient overlap with the fixed compulsory block would exceed the size budget. The [forest](Forest/Proof.md) starts at 419 and sat. Its 483 proved prime labels are outside A, smaller than q and unable to supply P. A candidate child is paid **only** when it divides σ of its actual parent prime power. Subtrees have unique ownership. The complete ordinary-exponent minimum gives mass `log10(M)=284.7870038…`; this is not the product of all 483 vertex squares.

Remove X, q and the full components of the realized forest from N; call the remainder Y. The q-supplier lies in Y, as must every remaining P-supplier. Therefore `q P^(57−i) | σ(Y)` and `σ(Y)/Y ≤ 2`. For each of the seven windows, the integer test `X M (2P^i−1)^2 P^(57−i) > 2·10^2400` passes, with the weakest margin a factor of 18.98 at i=51. A distinct 28-cell supplier pricing also passes (weakest factor 25.31). The [second implementation](ForestAudit.md) uses no project imports, checks primality chains and 106,978 size-admissible even exponents, including the high tails. CRT and the V22 intersection are cross-checks, **not** assumptions needed to eliminate the fiber.

## Audit of the supplied strategy

| Claim | Finding and scope |
|---|---|
| 667 leaves intersect seven windows | [Exact leaf-by-leaf replay](Leaves/Proof.md): 246 fixed Euler conflicts, 269 size conflicts after the gcd test, 152 survive **that** intersection. They do not all have the stated shape: 138 have 3 present but only 21 have exactly `{3,11}` present. Additional roadblock and exhaustive 3-exponent tests leave 62 distinct leaves, 356 leaf/window pairs. The separate forest closes all of them. |
| `(i,u)=(51,6)`: 470 tests, zero hits | [Reconstructed intervals](CRT/Proof.md): confirmed 191+279 for the uniform overestimate. Intersect all admissible exponent/multiplicity bounds first and there are 191+0. Neither interpretation assumes a factorization of A. Exact complementary-cofactor/polynomial witnesses also close both `u=5` cells and [three u=4 cells](Lattice/Proof.md). |
| Pure non-supplier forest and ~286-digit threshold | The 116 vertices below and including 419 in the old subtree are not all simultaneously forced. Its true minimum plus the satellite square gives only 121.105 log units. Rebuilt a larger conditional forest. The reduced remaining demand is at most six, with **zero** weight-12 deficit for ordinary suppliers. The sharp worst threshold is 283.384, not 285.9; the geometric alternative uses 283.509. Predictions based only on number of edges or analogies with another root were not used. |
| High Euler windows, exteriority, exponent 1 | [Independent arithmetic](Windows.md) reproduces the eight reported lower endpoints, including exclusion of i=0 for h=22,28,30, and the five sets of 11/10/10/9/7 single-exponent windows. The supply of the Euler power itself further forces exponent 1 at 28,30. Then [forest transfer](Transfer.py) promotes already-required vertices to roots (deleting their incoming edges) and charges other known primes once; [independent check](CheckTransfer.py) reprices every even exponent by modular divisibility. No unidentified cofactor mass is added to a forest/demand product. |
| 105 and four low factorizations | Verified exactly: `I(7^18)·13/9·6/5>2`, so the three disjoint support cases are 3 only / 5 only / neither. The completely factored objects are `419σ(P^h)` for h=2,4,6,12, **not** arbitrary later σ values. [Low-axis replay](Low/Proof.md) revalidates the primes, forces donor children only on applicable exponents, accounts for all Euler positions, and enumerates the two largest valuations (three at 12). |
| `ExactPricing2400`, removing E=1, roughness and projected gains | Replayed the unchanged [weighted controls](../Dec04Frontier2400/LowKeys/Weighted718/Proof.md). The [stock pricing kernel](../ExactPricing2400/Pricing.py) keeps distinct routine and special exterior costs; E=1 is a real outside Euler possibility when not independently placed/paid. No blanket removal or generic gain claimed. The conditionally priced packets here keep Euler explicit. Except for bounds explicitly replayed in these packets, the report's other roughness tables, cutoffs, timings, literature-derived constraints and speculative forest/character gains are not certified by this PR. |

## Exact lower-fiber complements

Numbers below are **retained tuples**, not solutions. Within a row the disjoint supports are ordered `3 only / 5 only / neither`. Exponents outside the included endpoints or unscanned spaces are not silently promoted.

| h | Status and residual tuples |
|---:|---|
|2|Open: 520 / 329 / 297 exact pairs on the two largest roots.|
|4|Open: 147 / 121 / 82 exact pairs.|
|6|Open: 50 / 37 / 31 exact pairs after rebuilding the entire prefix.|
|12|Open: 52 / 65 / 25 exact triples. The largest 85-digit root has exponent 2,4,6; 4 only on 5-support.|

Use the actual [pair lists](Low/Certificate.json) and [refinements](Low/Prefix.json), not Cartesian products of their one-coordinate projections. The statement that a tuple survives is relative to these finite filters, not an assertion of feasibility.

## Remaining high windows (inclusive)

All seven open high fibers require an exterior Euler prime **of exponent exactly one**. Unknown ordinary factors/exponents within the following cells remain open.

|h|remaining i = v_P(q+1)|additional restriction|
|---:|---:|---|
|22|11–21|A further [four-root forest](H22/Proof.md) eliminates all exponent-five alternatives and raises the lower endpoint to 11. Its selected 137 vertices supply no P and cost at least `10^336.023…` in product (log quoted for orientation only).|
|28|17–27|[Transferred forest](Transfer.json).|
|30|19–29|Same.|
|36|26–35|Same.|
|40|31–39|Same, including promotion of 83 to its own root.|
|42|33–41|Same.|
|46|39–45|A separate [508-vertex forest and quotient test](Joint/Proof.md) eliminate 37 and 38. Every q-supplier r divides `A46=σ(P^46)/48658061674967`. Put `u=v_P(σ(r^g))`; `max(0,42−i) ≤ u ≤ 45−i`. If u>0, `r²|A46`. Use the [full triples](Joint/Cases46.json), not these projections alone.|

**Where to resume.** At h=46, i=39 only order 13 and exponent g=12 remain. The u=6 case even has `v_r(A46)=7`, giving a concrete next test of the certified polynomial method rather than a new factorization assumption. Independently, h=12's 142 retained support/triples are a small exact queue for deeper conditional sigma factors and Euler placement. Neither is reduced to a generic scan of an unknown cofactor.

## Offline reproduction

From the repository root on Python 3.11+, use the following. Discovery scripts, SymPy, FLINT, remote factor databases and local caches are **not** verification dependencies.

```sh
# Stand-alone full h=58 proof, no project imports:
python -I -S -B Research/P7I00007/CheckForest.py
# Full packet incl. historical domain, leaf and CRT audits, negative tests,
# disjoint support tuples and later h=22/46 refinements:
python -I -S -B Research/P7I00007/Verify.py
```

The [machine-readable checkpoint](Frontier.json) combines the certified complements. A local replay pass is not peer review or acceptance into main. No shard count is incremented and no other PR is merged. Report audited: user-supplied markdown, SHA-256 `533757a6172aef77f22861f5df902bf3d3ab909da679673452e8c16857b92581` (exact attachment bytes).
