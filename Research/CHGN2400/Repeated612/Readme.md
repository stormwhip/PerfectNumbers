# Multiplicity ladder for the open `(13,612)` block

For `A=Φ613(13)=(13^613−1)/12`, the [certificate](Certificate.json.gz) proves the following unconditional integer implications for every `r>1`:

| Multiplicity tested | Excluded depth `b` (and above) | Consequence when `r^m|A` |
|---:|---:|---:|
| 1 | 164 | depth ≤163 |
| 2 | 90 | depth ≤89 |
| 3 | 64 | depth ≤63 |
| 4 | 52 | depth ≤51 |

The named historical [simple-divisor consequence](../../LiteratureBreakthrough2400/ThirteenQuadratic.md#L3-L5) gave depth ≤357 for internal prime bases; the [historical repeated-divisor bound](../../Session20261126/Anonymous/AnonymousGuard.md#L13-L15) gave ≤123. The last two rows are stronger where a higher ordinary exponent needs to be budgeted against a partially paid block. This packet is not a claim of factorization, squarefreeness, or closure.

## Proof windows

The prime index 613 and `13≢1 mod 613` ensure that every prime divisor of `A` gives order 613 for 13; every divisor is therefore `1 mod 1226`. The [checker](VerifyLadder.py) reconstructs both simple cubic Hensel classes at each depth, intersects with `1 mod 1226`, and checks unit conditions. At multiplicity one it covers both direct and reciprocal sides. At multiplicity `m>1`, every possible `r` lies in `2≤r≤⌊A^(1/m)⌋`, so no reciprocal side is needed. Both cases enforce contiguous endpoints in the actual progression, not a lattice routine's claim of coverage.

For a progression centered in the window, write `r=s(x₀+w)+a` and `f(w)=w+c`, `c≡x₀+as⁻¹ mod A`. At a true solution, `r|f(w)` and `r^m|A`. Degree `j` uses the row `A^(u−floor(k/m)) w^(j−k) f(w)^k`, with `k=min(j,mu)`. Its value is divisible by `r^(mu)` since `m·(u−floor(k/m))+k≥mu`. The checker verifies exact lattice membership and a strict centered coefficient norm bound below `min(r)^(mu)`, then uses the [parent exact integer root engine](../Verify.py) and exact divisibility. Optional [discovery](DiscoverLadder.py) uses FLINT, and no FLINT is used for verification.

## Sparse exterior-linear consequences

Assume canonical odd perfect `N≤10^2400`, `13^612∥N`, forbidden `7,11,19,31`, **at most two distinct prime factors of `A`**, and an exterior Euler prime to the first power. Put `s=v13(q+1)`. The accepted [historical bound](../../AstraFinalAfternoon2400/ElevenThirteen/FinalReceipt.md#L19-L19) supplies `s≤535`; no use is made of the later, not independently integrated `s≤534` endpoint.

Designate one existing low row: not every prime of `A` can have primitive cubic depth ≥2, because `A³≢1 mod 169`. At order one, the length shift supplies at most two; at order three it supplies at most one, so one row contributes at most two in total. If a second internal row exists, let `u` be its **actual** 13-flow even when `u≤2`, and use `u=0` only if no second row exists. As `q` is exterior, all internal rows are ordinary. The exact maximum is bounded here by `u≤163`: positive shifted cubic flow requires `h≥38` and the checked `13^612·13^(19·82)>2^19·10^2400` gives `u≤82` in that shifted case. At a positive primitive cubic depth `d`, the CRT-product/gcd check proves `r>10^5·13^d` for all `d≤163`. Thus for `u>0` in the priced buckets one can safely use `d≥u−[u≤82]`; at low flow this relaxation may merely give zero and is never billed.

If a certified threshold `(m,b)` has `d≥b`, the compulsory block pays at most `m−1` copies of this prime. If the actual other row has exponent at least `h`, use the top-up `(10^5·13^d)^max(0,h+1−m)` beyond `A`. Combine these alternative lower bounds by **maximum**, not product. The general sparse case uses `h=2`; the separate high-row subcase assumes a second, non-designated row really exists and its exponent is at least 4. No high-row assumption is imposed on the general case; in particular one cannot infer it just from a positive shift or from membership in `A`.

The [pricing replay](VerifyPaydown.py) verifies the outside ordinary allowance `U=2771` by complete least cubic residues and safe composite filters, taking only one maximum ratio per base; its length terms are paid separately by the actual exponent. With top-up `K`, put `Q=max(5,2·13^s−1)`, `T=13^612·A·Q`, `v=max(0,612−s−2−u)`. The necessary inequality is `T·K·13^(2v)≤B·U`. If an exterior ordinary row emits `q` and sends `j` units to 13, it satisfies `r^h>2q·13^j/3`. Pricing only the **other** exterior rows then gives the necessary inequality `2T·Q·K·13^v≤3B·U`, because `j+2max(0,v−j)≥v`. If this fails for every `u`, every `q`-emitter is internal. The presence of an emitter follows from `σ(N)=2N` and exteriority; nothing here excludes an exterior Euler prime whose emitter is internal.

| Matched pricing test (all use the same simple depth 164) | Necessary `s` | `s` for which an exterior `q`-emitter is not excluded |
|---|---|---|
| Historical square cutoff 124, ordinary row | 41–535 | 41–446 |
| New square cutoff 90, ordinary row | **109–535** | **109–412** |
| New square cutoff 90 alone, other row exponent ≥4 | 109–535 | 109–412 |
| Through multiplicity three, other row exponent ≥4 | 159–535 | 159–387 |
| Full multiplicity ladder, other row exponent ≥4 | **183–535** | **183–375** |

Thus the repeated-divisor improvement removes 68 depths in the sparse exterior-linear subdomain and advances forced internality by 34 depths in the matched comparison. The cube/fourth-power rows remove another 74 depths and advance forced internality by another 37 depths **only in the explicitly high-other-row subcase**, compared to new square bounds there. These are improvements of relaxed necessary conditions, not counts of actual Euler primes or closed grid cells. The older [unrestricted emitter condition](../../AstraFinalAfternoon2400/Propagation/Anonymous13.md#L5-L10) started at 466; the lower new thresholds cannot be transferred without sparsity.

## Separate sparse internal-linear case

If the Euler prime has exponent one and instead divides `A`, keep the same sparsity hypothesis and define `u` to be the actual flow of the other prime of `A` (zero if absent). Since `q∈A` has already been paid, the necessary comparison is `13^612·A·K·13^(2max(0,612−s−u))≤B·U`: no disjoint exterior Euler factor or low ordinary row remains. Use square-cutoff top-ups as above. The same exact replay excludes `s≤56` in this distinct location, versus `s≤22` in the matched depth-124 control. With the [earlier internal Euler cap](../EulerPilot/Readme.md), this gives **57≤s≤164**. The upper endpoint is inherited, not a new CHGN Euler-class result.

## Replay

The [receipt](Certificate.json.gz) covers 188 windows (56, 50, 44, and 38 respectively). Its size is 1,372,154 bytes and SHA-256 is `64a3a2868e46af3884875385c00945c894a2da6441767379232ce195871c483c`.

```text
python -I -S -B Research/CHGN2400/Repeated612/VerifyLadder.py
python -I -S -B Research/CHGN2400/Repeated612/VerifyPaydown.py
python -I -S -B Research/CHGN2400/Repeated612/TestLadder.py
```
