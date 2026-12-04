# Exact first height 18: continuation certificates

Scope throughout: odd perfect `N ≤ 10^2400` with exact `19^30 ‖ N`, `T^18 ‖ N`, `42409^h ‖ N`, where `T=σ(19^30)`. The 15 original second-height labels are bound to the historical [coverage](../../Coverage.json); nothing here calls the checkpoint's aggregate entry. These deltas do not close the original first height or the shard.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/C/Verify.py 24 26 28 --check
```

[The binder](Verify.py) derives the compulsory primary axis from its exact occurrence in the fixed-row output, enumerates all raw heights below the strict naked size tail, and tests Euler compatibility, exact oversupply, fixed-component abundancy and size. It only removes a whole original cell if every arithmetic-live height closes. [Scope.py](Scope.py) authenticates the fixed inputs and chosen secondary factors: deterministic MR64, bundled ECPP, or an explicit Pocklington witness. A partial factorization is only ever a source of positive verified owners; every remaining quotient is retained.

## Whole h28: three exact owner heights

For `h=28`, the authenticated full secondary product has largest prime `P=42526362956769321296169587048864899850955315395041848262425539134773976844166497603758733`. The exact size tail begins at 10 and only `{1,2,4}` survive the arithmetic state checks. The `P^1` row already fixes Euler; the two-target price gives a strict integer contradiction independently of `P^2`. For `P^4`, the two-target calculation excludes all Euler roles. For the `P^2` leaf, the full target list is `(T,42409,P)` with outstanding valuations `(17,27,1)`. Its forced prime `1049839291` is proved by MR64 and exact division of `σ(P²)`. Both inherited and explicit factors are scoped to the actual exact prefix, not assumed to divide other states.

## Separate scalar inequalities, not additive prices

[Multi.py](Multi.py) takes the certified raw lower price `L = X Y² · ∏ ordinary_minimum / bank` from [the multi-target arithmetic verifier](../../../Dec04Frontier2400/Root1930/LeadCells/ManyTargets.py). `X` is the fixed input, `Y` the remaining target mass. A real linear Euler prime `q` has exact return `M` and costs `q/M²`; each named row costs at least its ordinary minimum. The named/nonlinear alternative costs at least `L/nl` and is immediately strict on `P²` (floor 2872). No negative probable-prime claim enters the price.

Write the forced output outside `X` as `D`. The named ordinary extra copies cost at least `E` above their exponents prepaid in `D`. The anonymous component of `D` is split into pairwise coprime factors `Z_i` after removing the fixed and named primes and merging shared factors. Each nonsquare `Z_i` must contribute at least one further odd-valuation prime when all its owners are ordinary; its magnitude is lower-bounded by exact trial valuation (`10001` if no smaller possible odd-valuation prime is found). These parity multipliers are disjoint from `X`, the peeled named ledger and other blocks. The calculation may discard the entire emitter's own block and its premium, but not those of unrelated blocks.

- **Interior `q`:** it is already prepaid once in `D`. At most one anonymous block contains it, so only that block's parity premium can be dropped. Use `q ≤ ⌊B M²/L⌋` and positivity of `Z_i/q`, with `q≡−1 (mod M)`. If the block is a nonramified divisor of an odd prime-index cyclotomic, both positive divisors are `1 mod 2d`; otherwise only the trivial odd restriction is imposed. Inclusive shorter CRT intervals are exhaustively divided only below the explicit cap. Long intervals retain the coordinate.
- **Exterior `q`, named emitting row:** each candidate emitter's actual even height and exact return vector replace its own booked row, not a different row. On extra input, pay its actual excess above `D`, every other named minimum, and all anonymous parity premiums. On return pricing, apply both the baseline solo ceiling and the actual named-row replacement price. The stripped emitter output must have positive cofactor in `−C mod M`.
- **Exterior `q`, anonymous emitting row:** since `v_q(N)=1`, exactly one ordinary row `W=r^a` emits it. If `H` is that row's target return, then `qH ≤ σ(W) < 3W/2`, and the source-dependent remaining budget `K` gives `qW ≤ K`. Independently, the raw return price gives `N > 2Lq²/(3M²H)`, replacing only this row's generic price; the generic discount bank is retained, which can only weaken the estimate. Enumerate all `H` dividing `Y/M`. The price, mass and solo ceilings on `q` must hold simultaneously at that exact `H`; enforce `q=2Mm−1` with odd `m` and the exact target valuations. The code omits no large multiplier range: an untested range with a feasible interval is open.

For `(18,28,P,2)`, no interior CRT interval or exterior role window remains, so together with heights 1 and 4 the whole original cell is excluded.

## Whole h26: six exact owner heights

The full secondary output is authenticated after the exact split of the 71-digit remaining factor into `2198434609497007190601109 × 8510209621384767948116416045130545083538986229`; see [both ECPP chains](H26Primes.json). The larger prime is forced. Its exact arithmetic axis is `{1,2,4,5,6,8}` with strict naked tail 18. Strict partial abundancy closes heights 1, 2, 5 and 8, and the two-target verifier closes 6. The remaining height 4 takes the same three-target proof as h28, with named/nonlinear floor 2974 and all three linear-position sets empty.

## Whole h24: three exact owner heights

The maximum authenticated secondary factor `P=4352213479400770817909729422844732897758883974637251` is forced and its complete arithmetic axis is `{2,4,6}`, strict naked tail 16. At height 2, factor `σ(P²)=3·79·229·6408998594096143·53841033139765574887·4031492972222007614534827·250880601818897969368480650056057187823` exactly, with [bundled daughter ECPP](H24Daughter.json) for all factors beyond the deterministic 64-bit range. Heights 2 and 6 admit strict two-target floor bounds at least 2775 and 2787 respectively. Height 4 admits the three-target bound, with named/nonlinear floor 2971 and all linear alternatives empty.

## Local exact refinements (not whole cells)

- h18: the main receipt leaves only height 2 at `14863990260970928454597793518456513408240824053498335813959323819651`; height 4 closes by the three-receiver price and all empty linear alternatives, and 6 by the two-receiver bound. [The separate h18 second axis](H18.py) then proves that `v_277863066643770241` lies in `{2,4,6,8}` rather than the full fourteen arithmetic heights (tail 37). Its [receipt](H18Receipt.json) records the fixed-square output and the three-target closures at heights 10 and 12. The [separate tighter cut](H18Finer.py) certifies exact height 8 (floor 2747; no linear positions), so the combined second-axis residual is `{2,4,6}`. In the remaining second square only, [the third axis](H18Third.py) proves `v_193503468182156146917145368022477=2` (one of seven original exact heights; strict tail 19). This does not restrict second heights 4 or 6.
- h20: the main receipt leaves `{2,4,6,8}` at `2233708923792387433596542527687`. Height 12 closes by the two-receiver bound. Height 10 uses the same source-sensitive role matrix with two receivers; the only nonempty interior arithmetic intervals close after 16,568 exact divisions. [A separate factor-and-price cut](H20High.py) proves heights 4 and 6 with exact full outputs and [bundled ECPP](H20HighPrimes.json), leaving `{2,8}` after union. The lower-bound floors are at least 2777 and 2797 respectively. [An additional height-8 certificate](H20Eight.py) uses exact factors 1052413 and 151237 and the three-receiver price, retaining floor 3097 with all linear-role sets empty; the combined primary cover leaves height 2.

## Whole h22: three nested axes

The main receipt leaves height 2 at `P=345187481138292622844800886903949717095755146452651593639933`. The [separate nested check](H22.py) splits that exact child on `Q=3486723252108824265000136441` with eight arithmetic heights and strict naked tail 23. The [nested receipt](H22Receipt.json) leaves just `v_Q=2`; the full square output of `Q` is checked with [its daughter ECPP](H22Daughter.json), and heights 6 and 8 close by three-target bounds with named/nonlinear floors 2904 and 3068 respectively. The double square has only the anonymous exterior linear role left with 30 necessary coordinates. The [third axis](H22Third.py) splits that exact leaf on `R=8881117059883696424333079044238275015950836673`. Of `{1,2,4,5,6}` (tail 13), the two-receiver test closes 1,4,5,6, and the three-target `(T,S,P)` proof closes the last height 2 with floor 2758 in named/nonlinear and no linear-position window. The [whole binder](H22Whole.py) checks the exact singleton residual at each graft and requires an empty final complement. Its complete local cold replay produced [the whole h22 receipt](H22WholeReceipt.json) in 273 seconds on Windows (no historical total entry). As a cross-check on the terminal triple square, the unmodified four-target price `(T,S,P,R)` yields strict named/nonlinear and linear floors 2814 and 2431.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/C/Verify.py 18 20 22 --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/C/H18.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/C/H18Finer.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/C/H22.py --check
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/C/H22Whole.py --check
```

See the [receipt](Receipt.json) for the bound exact rows and untouched complementary cells. Use `closed_cells`, not a count of descendants, when adjusting shard coverage. [LocalFacts.py](LocalFacts.py) is discovery only and is never imported by replay.
