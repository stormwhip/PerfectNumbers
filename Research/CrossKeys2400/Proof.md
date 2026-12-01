# Cross-key complete first-fiber exclusions at `10^2400`

Frozen `main`: `b432094fc9f9811f2a35c4e36bad1884f19ba519`. Canonical support order is `19,7,11,31,13,3,5,17`; e.g. canonical root 11 entails `19,7 ∤ N`, and canonical root 13 entails `19,7,11,31 ∤ N`. All results are for odd perfect numbers with `N ≤ 10^2400`. No complete key or shard is claimed.

## Publishable exact packets

| Key | New complete first fibers | Coverage before → after | Left |
|---|---|---:|---:|
| `(11,16)` | [`16,46,60`](FiberPacket11x16.json.gz), [`52`](Fiber52x11x16.json.gz) | 29/47 → 33/47 | 14 |
| `(11,18)` | [`25,33,40`](FiberPacket11x18.json.gz), [`16,17,26,28,52`](FiberSupplement11x18.json.gz), [`24`](Fiber24x11x18.json.gz) | 16/37 → 25/37 | 12 |
| `(13,4)` | [`85,102,128,142,148,185,186,196,226,228,240`](FiberPacket13x4.json.gz) | 28/122 → 39/122 | 83 |
| `(11,4)` | [36 zero-edge fibers](FiberPacket11x4.json.gz) | 42/211 → 78/211 | 133 |

[Shortest-key replay](ReplayShortest.json) records the first two packets. The [supplemental replay](ReplaySupplement11x18.json) checks the two disjoint packets at `(11,18)` and derives the joint remaining list. The [larger-key receipt](ReplayLarge.json) records the `(13,4)` and `(11,4)` joint cold run (1218.235 s), with tightest floors 2420 and 2401 respectively. Old coverage is reconstructed from the frozen original [forest ledger](../AstraFinalAfternoon2400/ElevenThirteen/ForestCoverage.json) and separately accepted nested fibers: `(11,16)` has `{10,13,25,26}`, `(11,18)` has `{9}`. The historical `(11,16)` `f60` full-fiber claim was withdrawn; only its audited v2 partial slices are used below. New complete fibers are disjoint from the published complete sets.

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

### `(11,16):60` — completing the corrected price split without a factor database

Set `t=50544702849929377=σ(11^16)`, `f=60`, and `A=σ(t^60)`. The repaired frozen v2 price certificate excludes all `α≥5`, and `α=1` when `i=v_t(e+1)≤35`, for the external Euler prime `e`. It also gives `i≤59`. The new argument excludes **exactly the missing range** `α=1, i=36..59`:

1. Since `e≡1 mod 4` and `e≡−1 mod t^i`, `e≥Q_i=2t^i−1`. Neither fixed prime 11 nor `t` is Euler in this fiber.
2. If `e|A`, then `A/e≡−A mod t^i`, so `A/e≥r_i`, where `r_i=(-A) mod t^i=t^i−σ(t^(i−1))>0`. Hence `A≥Q_i r_i`. The verifier checks `Q_i r_i>A` for all 24 missing `i`. Therefore `gcd(e,XD)=1` (here `D=A` and `X=11^16 t^60`).
3. It follows that `N≥X D e≥X D Q_i>10^2400`. The new range has minimum decimal floor 2622. The checker actually cold-runs the frozen v2 script when replaying this method, and reports the SHA-256 of its v2 data. This is not the withdrawn v1 argument.

### Faster `(11,4)` replay alternative

The [27-fiber fast subset](FiberPacket11x4Fast.json.gz) uses only roots of at most 390 decimal digits, is 193,100 bytes, and [cold-replays](Replay11x4Fast.json) in 47.093 seconds with tightest floor 2401. Use it **instead of**, never in addition to, the full 36-fiber packet. This alternative alone gives 69/211 covered, 142 remaining; the full packet gives 78/211, 133 remaining.

### Complete `(11,16):52` via non-supplier mass

The [full certificate](Fiber52x11x16.json.gz) and [strict coverage wrapper](Full52.py) inherit only the corrected frozen v2 price work, which excludes `α≥5` and `α=1, i=0..11`. A 160-prime independently verified non-supplier forest exhausts `i=12..26` by disjoint price multiplication and `i=26..51` by a net valuation charge after removing support already paid by `XD`. The overlap at `i=26` is reconciled on the full exact set. The tightest selected floor is **2426**. Run `python -I -S -B Research/CrossKeys2400/Full52.py --repo . --packet Research/CrossKeys2400/Fiber52x11x16.json.gz`; see the [full receipt](ReplayFull52.json).

### Historical partial `(11,16):52` supplement (superseded for coverage)

The same quotient residue excludes overlap of the external Euler prime with `XD` in the high valuation range for `f52`. Using two small forced ordinary roots, `38903` and `987391`, adds enough guaranteed mass to exclude `α=1, i=36..51` at minimum floor 2405. For every explicitly charged outgoing sum its full value lies below the Euler-prime lower bound; the power-only tail uses no sigma charge. Thus the Euler prime is not charged twice. A second calculation multiplies the frozen supply-price bound by a disjoint minimum mass from the same two roots; a deeper 22-prime forest extends the low interval to `i=12..19`. The [combined partial receipt](ReplayPartial52Union.json) records 29 historical exclusions, leaving `α=1, i=20..30` in the smaller certificate (subsequently resolved by the full certificate). The two proofs overlap on `i=12,13,14`, which are counted once. This is not a complete fiber. Run `python -I -S -B Research/CrossKeys2400/Partial52Union.py --repo .` to replay it.

### `(11,18):24` — intersection of two exact valuation domains

The two forced pivots independently leave three and one values. Their joint residual is exactly `{(1,4),(2,4),(4,4)}`. [The join receipt](ReplayFull24x11x18.json) replays the two domains and these three cases, requiring the whole Cartesian residual (no missing or duplicate tuple). Later split leaves use 152 strict zero-edge arithmetic bounds, floors 2401–4423.

## Offline replay

After copying the white-listed files to `Research/CrossKeys2400/`, run from the repository root:

```text
python -I -S -B Research/CrossKeys2400/Verify.py --repo . Research/CrossKeys2400/FiberPacket11x16.json.gz Research/CrossKeys2400/FiberPacket11x18.json.gz Research/CrossKeys2400/FiberSupplement11x18.json.gz Research/CrossKeys2400/Fiber24x11x18.json.gz Research/CrossKeys2400/FiberPacket13x4.json.gz Research/CrossKeys2400/FiberPacket11x4.json.gz
```

`--output` requests an optional JSON replay receipt in the verifier directory. Multiple disjoint packets for the same key may be passed; duplicate `(key,f)` claims are rejected. Every used large prime has an inline PARI-generated ECPP chain independently replayed by the frozen affine and projective implementations; 64-bit primes use deterministic bases. The verifier never queries FactorDB or runs PARI. Discovery consisted of trialing 302 exact cyclotomic blocks for four keys against public hints, checking exact divisibility, then certifying only winning roots; public labels are not evidence.
