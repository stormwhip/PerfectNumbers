# Cross-key complete first-fiber exclusions at `10^2400`

Frozen `main`: `b432094fc9f9811f2a35c4e36bad1884f19ba519`. Canonical support order is `19,7,11,31,13,3,5,17`; e.g. canonical root 11 entails `19,7 ∤ N`, and canonical root 13 entails `19,7,11,31 ∤ N`. All results are for odd perfect numbers with `N ≤ 10^2400`. No complete key or shard is claimed.

## Publishable exact packets

| Key | New complete first fibers | Coverage before → after | Left |
|---|---|---:|---:|
| `(11,16)` | [`16,46,60`](FiberPacket11x16.json.gz), [`24`](Fiber24x11x16.json.gz), [`52`](Fiber52x11x16.json.gz) | 29/47 → 34/47 | 13 |

| `(11,18)` | [`4`](Fiber04x11x18.json.gz), [`5`](Fiber05x11x18.json.gz), [`10`](Fiber10x11x18.json.gz), [`12`](Fiber12x11x18.json.gz), [`25,33,40`](FiberPacket11x18.json.gz), [`16,17,26,28,52`](FiberSupplement11x18.json.gz), [`24`](Fiber24x11x18.json.gz), [`22`](Fiber22x11x18.json.gz), [`36`](Fiber36x11x18.json.gz), [`42`](Fiber42x11x18.json.gz), [`46`](Fiber46x11x18.json.gz) | 16/37 → 33/37 | 4 |
| `(13,4)` | [`85,102,128,142,148,185,186,196,226,228,240`](FiberPacket13x4.json.gz) | 28/122 → 39/122 | 83 |
| `(11,4)` | [36 zero-edge fibers](FiberPacket11x4.json.gz) | 42/211 → 78/211 | 133 |

[Shortest-key replay](ReplayShortest.json) records the first two packets. The [supplemental replay](ReplaySupplement11x18.json) checks the two disjoint packets at `(11,18)` and derives the joint remaining list. The [larger-key receipt](ReplayLarge.json) records the `(13,4)` and `(11,4)` joint cold run (1218.235 s), with tightest floors 2420 and 2401 respectively. Old coverage is reconstructed from the frozen original [forest ledger](../AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json) and separately accepted nested fibers: `(11,16)` has `{10,13,25,26}`, `(11,18)` has `{9}`. The historical `α≥5` argument for `(11,16):52,60` is not used; see the [replacement all-order proof](PriceAudit.md). New complete fibers are disjoint from the published complete sets.

### Zero-edge and nested terminals

For exact rows, compute `X=∏p^a`, `A=oddpart(∏σ(p^a))` and `D=strip(A,rad(X))`; `XD|N`. For each explicit prime root `z|D`, charge its least admissible cost `z^k·strip(oddpart(σ(z^k)),XD)` at `k≥v_z(D)`, backed by the monotone power-only tail. Remove each charged `z^v` from the baseline `XD`. For roots whose divisor sums share an outside prime, the outgoing valuations add in `σ(N)`, so the associated stripped integers multiply without a coprimality assumption. Allow at most one Euler root, or none when an exact row already spends that slot. The standard-library checker replays both the frozen branch-aware forest and a separate integer parity calculation; exact integer results must agree and strictly exceed `10^2400`.

| Fiber | Certificate structure | Strict lower bound floor |
|---|---|---:|
| `(11,16):16` | 171-digit prime, exact `v=4`; next 47-digit prime has `v∈{2,4}` | 2441, 2406 |
| `(11,16):46` | one 760-digit root, no edges | 3194 |
| `(11,18):16` | 220-digit split prime, `v∈{1,4}`; next roots 130 and 82 digits respectively | 2406, 2502, 2527, 2520 |
| `(11,18):25` | one 210-digit root, no edges | 2423 |
| `(11,18):33` | one 220-digit root, no edges | 2791 |
| `(11,18):40` | one 744-digit root, no edges | 3178 |
| `(11,18):28` | 512-digit split prime, exact domain `{1}`, strict size tail begins at 4; abundance terminal | contradiction |

For `f28`, the unique split exponent is odd and spends the Euler slot. Its exact divisor sum forces both 3 and 5. They must have even exponents. If `v_3=2`, the additional `σ(3²)=13` forces at least `13²`; otherwise `v_3≥4`. The verifier checks the strict abundance inequality in both cases with the exact fixed rows and `v_5≥2`.

### `(11,16):24` — recursive exact pivot domains

The certified 43-digit initial forced prime has exact admissible exponents `{2,4,8,10,12,14,16,18}` before its strict tail. Recursing on further certified forced primes verifies 70 terminal leaves and every exact exponent tail. The [cold receipt](ReplayFull24x11x16.json) binds 46 ECPP subjects to the packet; the tightest integer lower bound is strictly above `10^2400`.

### `(11,16):52,60` all-order Euler repair

The temporary suspension is lifted: [the high-Euler audit and replacement proof](PriceAudit.md) independently re-price every eligible order. Full coverage requires both the new high-Euler proof and the `α=1` proof.

### Faster `(11,4)` replay alternative

The [27-fiber fast subset](FiberPacket11x4Fast.json.gz) uses only roots of at most 390 decimal digits, is 193,100 bytes, and [cold-replays](Replay11x4Fast.json) in 47.093 seconds with tightest floor 2401. Use it **instead of**, never in addition to, the full 36-fiber packet. This alternative alone gives 69/211 covered, 142 remaining; the full packet gives 78/211, 133 remaining.

### `(11,18):10` — recursive exact split at a 129-digit prime

The first forced pivot has domain `{4,6}`. Recursive exact splits check 164 terminals, with 60 ECPP subjects and maximum nested depth seven. All strict size tails are computed before accepting the finite children; see [the cold proof receipt](ReplayFull10x11x18.json).

### `(11,18):36` — split on the Euler prime's location

[The same verifier](GenericPrice.py) now distinguishes an exterior Euler prime from each eligible forest vertex. For a specified vertex it reprices only the unique path to that vertex and retains unrelated ordinary branches. It can charge a large Euler power separately only after proving its base cannot supply the pivot at any admissible Euler order. For `f=36` the 614 certified vertices (151 ECPP subjects) yield floors 2612 for `α≥5` and at least 2555 for every capped `α=1` case. [Cold receipt](ReplayFull36x11x18.json).

```text
python -I -S -B Research/CrossKeys2400/GenericPrice.py --repo . --key 11:18 --fiber 36 --packet Research/CrossKeys2400/Fiber36x11x18.json.gz
```

### `(11,18):42` — guaranteed ordinary subforest

[The reusable verifier](GenericPrice.py) clips a forest at any node that could be the Euler prime, preserving only guaranteed ordinary nodes and their proven consequences. The `α≥5` branch then combines this disjoint mass with all-order pricing (floor 2463). With `α=1`, cap the Euler contribution at `d=f−1`; `i=d` represents the entire tail. This permits a stronger subforest consisting of nodes that are ordinary by parity or below the Euler-prime lower bound. The ordinary-price side covers `i=0,…,21`, and independent net-mass plus quotient exclusion covers `i=21,…,41`; minimum combined floor 2406. [Cold receipt](ReplayFull42x11x18.json).

```text
python -I -S -B Research/CrossKeys2400/GenericPrice.py --repo . --key 11:18 --fiber 42 --packet Research/CrossKeys2400/Fiber42x11x18.json.gz
```

### `(11,18):46` — all Euler orders plus non-supplier mass

[The independent full-fiber verifier](Full46.py) certifies a floor of 2573 for `α≥5`, allowing every eligible multiplicative order. For `α=1`, it checks every exact supply `i=0,…,45`; the minimum decimal floor is 2411. The disjoint non-supplier forest grows from `2351`, with 545 certified nodes (195 ECPP subjects), without factoring the 861-digit remainder. Its second use refunds valuations already paid by `σ(t^46)` and proves the Euler prime falls outside the known product. See [the cold receipt](ReplayFull46x11x18.json).

```text
python -I -S -B Research/CrossKeys2400/Full46.py --repo . --packet Research/CrossKeys2400/Fiber46x11x18.json.gz
```

### `(11,18):24` — intersection of two exact valuation domains

The two forced pivots independently leave three and one values. Their joint residual is exactly `{(1,4),(2,4),(4,4)}`. [The join receipt](ReplayFull24x11x18.json) replays the two domains and these three cases, requiring the whole Cartesian residual (no missing or duplicate tuple). Later split leaves use 152 strict zero-edge arithmetic bounds, floors 2401–4423.

## Offline replay

The [aggregate driver](ScopeDigest.py) recomputes the complete disjoint union against the frozen first-fiber tables. The [66-fiber cold receipt](ReplayExactUnion.json) plus the disjoint [f12](ReplayFull12x11x18.json), [f4](ReplayFull04x11x18.json) and [f5](ReplayFull05x11x18.json) receipts cover **69 added first fibers across four keys**, with no whole key or shard closed. The current driver includes these additional fibers; the 66-fiber receipt records the earlier run. Separately, [the partial replay](ReplayPartial08And30x11x18.json) verifies 21/23 cases at [`f=8`](Fiber08Partial11x18.json.gz), leaving `{1,4}`, and 26/32 at [`f=30`](Fiber30Partial11x18.json.gz), leaving `{4,6,22,24,46,60}`. Neither adds a complete fiber; `(11,18)` still has first values `{1,2,8,30}` open. From the repository root run:

```text
python -I -S -B Research/CrossKeys2400/ScopeDigest.py --repo .
```

For only the original direct/nested packet family, run:

```text
python -I -S -B Research/CrossKeys2400/Verify.py --repo . Research/CrossKeys2400/FiberPacket11x16.json.gz Research/CrossKeys2400/FiberPacket11x18.json.gz Research/CrossKeys2400/FiberSupplement11x18.json.gz Research/CrossKeys2400/Fiber24x11x18.json.gz Research/CrossKeys2400/Fiber22x11x18.json.gz Research/CrossKeys2400/FiberPacket13x4.json.gz Research/CrossKeys2400/FiberPacket11x4.json.gz
```

`--output` requests an optional JSON replay receipt in the verifier directory. Multiple disjoint packets for the same key may be passed; duplicate `(key,f)` claims are rejected. Every used large prime has an inline PARI-generated ECPP chain independently replayed by the frozen affine and projective implementations; 64-bit primes use deterministic bases. The verifier never queries FactorDB or runs PARI. Discovery consisted of trialing 302 exact cyclotomic blocks for four keys against public hints, checking exact divisibility, then certifying only winning roots; public labels are not evidence.
