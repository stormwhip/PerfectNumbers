# Exact f12/h64 cover

This excludes only `(v19,vT,v130027)=(30,12,64)` for the inherited `N≤10^2400` problem. The standalone [checker](Close64.py) reconstructs the original cell, with no support bans or assumptions about the anonymous cofactor.

## Mandatory splits

- `L=323382274313407144048000796065811867181823` divides `Φ13(130027)` exactly once in the unpaid demand. Its exact height spectrum is `{2,4,6,8,10}`. The raw monotone input tail starts at 21; all intervening heights not in the spectrum independently fail the exact-state checks (Euler parity, output overflow, or mass).
- At `vL=2`, `M=126580744002195484920010253865802472930756403124679257597635949153747` divides `σ(L²)` and the unpaid child demand exactly once. Its spectrum is `{2,4}`, with raw input tail starting at 11.
- The checker verifies the complete `Φ5(130027)`, `Φ13(130027)` and `σ(L²)` products; only three verified factors of `Φ65(130027)` enter, with the residual kept anonymous. Every booked factor is checked for primality and unpaid divisibility. `L` has a two-node Pocklington proof; `M` uses a local [ECPP chain](Primes.json). [FactorDB h64/Φ13](https://factordb.com/index.php?id=1100000000302842892), [partial h64/Φ65](https://factordb.com/index.php?id=1100000015490706330), and [L² output](https://factordb.com/index.php?id=1100000005649307353) were read-only discovery sources, not replay inputs. The ECPP chain was produced with one 12-second-capped, single-thread PARI invocation; the checker itself requires no PARI, network or prior log.

## All roles

At `vL=10`, a mandatory owner has neither an affordable ordinary height nor an affordable legal Euler height. At the other five disjoint leaves, [stock exact three-receiver pricing](../../../Dec04Frontier2400/Root1930/LeadCells/ManyTargets.py) gives `raw > B*worst`, excluding every named Euler placement and every anonymous nonlinear Euler placement. Named and unnamed discounts in that routine are separate; the selected third receiver is `L` or `M` depending on the leaf, while any omitted exact owner still participates in size and excess-output checks.

Any remaining Euler prime `q` is anonymous and linear. For each exact receiver product `m` the necessary window is `max(5,2m−1) ≤ q ≤ Bm²/raw`. An **exterior** Euler prime consumes new input outside the unpaid demand. Pay this demand, all named ordinary top-ups (no Euler owner is named in this case), and independent ordinary parity reserves from all pairwise coprime peeled blocks. Every projected lower endpoint strictly exceeds the resulting spare budget. This closes exterior linear Euler regardless of whether the emitter is named, lives in a prepaid block, or is itself free.

An **interior** Euler prime divides exactly one peeled block `Z`, and `gcd(index,Z)=1` excludes every ramified exception. If `q|Φ_d(p)` then `q≡1 (mod d)` by the exact order rule. Also `q≡1 (mod 4)` and `q≡−1 (mod m)`. Its complementary divisor `Z/q` satisfies the corresponding reciprocal congruences. Exact CRT and at most four reciprocal interval tightenings eliminate every joint window; there is no skipped nonempty window, divisor scan or probable-prime shortcut.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/Close64.py --check
```

The [cold replay receipt](H64Replay.jsonl) records all paths, strict comparison summaries, and the final whole-cell result (110.82 s, exit 0, serial). This runs only h64, never the overall verifier.

## Independent f12/h50 cover

The [h50 checker](H50.py) uses the same original `19^30 T^12` seed but a different compulsory portfolio: `L=1424481794728630105583549126585295755595857197522049042671` has exact spectrum `{2,4,6,8}` and first unaffordable height 18. At `L=2`, `M=2693336257469374652293371125512185900910138528129298310939102405235899841` has exact spectrum `{1,2,4,5}` and first unaffordable height 12. Both paid valuations are one. The checker authenticates [L's ECPP chain](H50Primes.json), [M's ECPP chain](H50NestedPrimes.json), full `Φ3(S)`, `Φ17(S)` and `σ(L²)` products, and the partial `Φ51(S)` hint 103. The [external Φ17](https://factordb.com/index.php?id=1100000000305771451) and [σ(L²)](https://factordb.com/index.php?id=1100000005968704699) lookups are discovery only. Each new ECPP chain used a separate single-thread 10-second-capped offline PARI invocation.

For `M=1,5` the fixed odd height fills Euler, so the strict exact ordinary price is enough. At every even-only leaf, the independent named/nonlinear price comparison and interior reciprocal CRT are as above. For remaining exterior coordinates, the full disjoint ordinary reserve first caps `q` alone. Three emitter placements exhaust the remainder (a new exterior Euler prime not in fixed output has a unique ordinary source, as its own `q+1` does not supply `q`):

1. **Named compulsory emitter.** Its exact ordinary option replaces its booked minimum in both mass and price. The chosen option's `σ` must be divisible by `q` with a complementary factor in residue `−σ mod m`, and its return labels must fit jointly with the Euler labels. All options fail at the lower Euler endpoint.
2. **Genuinely free emitter.** If `W=r^e` is its input, `H` its exact receiver-return product, and `U` its spare budget together with `q`, then `qW≤U` and `qH<3W/2`. The latter follows because `qH|σ(r^e)` (the unnamed `q` is distinct from all named receivers) and `r/(r−1)≤3/2`. Retaining the generic ordinary rebate only weakens the independent joint price inequality `N>raw·2q²/(3m²H)`. Hence `2q²H<3U` and `H>raw·2q²/(3Bm²)`. Check every compatible pair of endpoint labels by an exact binary search in the `S`-power slice.
3. **Anonymous emitter dividing a prepaid carrier.** The same two strict inequalities apply with just that single coprime carrier and its parity multiplier held out of `U`; all other escrow is retained. No carrier requires a factor/CRT sweep after the exact return projection.

For the anonymous roles the Euler progression prefix can be advanced at most 256 times, each discarded candidate failing an exact receiver valuation, the exterior coprimality requirement, or a fixed small-prime divisibility test. At the cap, the entire unscanned interval remains covered by the lower endpoint. Counts and the final spectrum cover are in the [h50 receipt](H50Replay.jsonl) (117.19 s, exit 0, serial). The two residual exterior projections have 294 and 363 coordinates at `(L,M)=(2,2)` and `L=4`, respectively; the remaining named, free and each individual carrier count is zero on both.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H50.py --check
```

## Adjacent h66: still open

The bounded [h66 diagnostic](Probe.py) verifies `19839830693` in `Φ67(130027)` (hint from [FactorDB](https://factordb.com/index.php?id=1100000014097031102)) and screens only the compulsory `P=854308671269` heights `1,2,4`. Height 1 has fixed Euler and strict ordinary price floor 2421. Height 2 retains 166 interior windows and 1484 coarse exterior coordinates; height 4 retains no interior window but 2394 coarse exterior coordinates. These are necessary-condition survivors, not solutions or closure claims. The unfactored remainder of `Φ67` was not submitted to long factoring; no paid service or total verification was used.
