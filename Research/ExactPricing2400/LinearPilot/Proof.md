# Linear Euler upper cutoff via necessary small ordinary mass

**Proved:** in the canonical `(31,268),3229^102` fiber with `N≤10^2400`, the Euler prime satisfies **`q<10^575`**, a factor 1,300,000 below the prior [strict cutoff `13·10^580`](../../Dec02Frontier2400/Scaled31Factor013Proof.md). The intermediate `q<10^580` and `q<10^579` proofs serve as matched-budget controls. This is an exterior-tail exclusion: any `q≥10^575` is larger than each compulsory block and its fifth power would exceed the global bound, so it necessarily occupies the exterior with exponent 1. No Nielsen lift is applied to the linear return. The matched `4001` two-sided grid comparator finds **111 additional complete cells** at `10^575` versus the frozen 23,881-open baseline, including 77 at `10^576`, 52 at `5·10^576`, 40 at `10^577`, and six at `10^578`; none were new at the two preceding thresholds. New wider bands are separate work, and their overlap must be removed before combining counts.

## 1. Small ordinary support has mass `>10^72`

Start with the historical exact two rows `X=31^268·3229^102`, bans `7,11,19`, and their [already certified rough blocks](../../Dec02Frontier2400/ThirtyOne583Proof.md#L3-L7) `A=σ(31^268)/3229`, `C=σ(3229^102)`, `D=AC`, with disjoint support and every prime at least `R=10^11+1`. Let `T=10^8`, `Q=10^580`, and assume the ordinary product of the actual prime powers based at `r≤T`, excluding fixed rows, is at most `K`. Enumerate its exact even exponents within this budget. In addition to covered forced primes, whenever there is no pending demand, consider the next least such small base. No actual small base is selected twice. Choosing a free base advances its lower floor; selecting a forced one does not advance the floor. The tracked factorization demand records valid exact source valuations only: it adds valuations from distinct sources as required by odd-perfectness, rejects a ban or an incoming valuation above an already exact exponent, and charges the even ceiling of each pending ordinary valuation. Contributions from as-yet unselected rows may be absent in this relaxation. On 3229 only 101 units are available to the new rows, since the fixed root supplies one.

Every selected row contributes its exact `σ(r^a)/r^a` to a rational abundance product with the exact fixed baseline. For an as-yet unselected small least base `r` with residual size budget `M`, there can be at most `k=max{u:r^(2u)≤M}` selected or unseen ordinary small bases of size `r` or larger; hence their combined abundance is at most `(r/(r−1))^k`. This decreases as the least-base cutoff increases. A proof accepts termination of natural free-base enumeration only when the exact bound drops below 2. Hitting the free-sieve sentinel with no valid abundance cutoff, or a large-only completion that cannot be rejected, raises an error instead of claiming exclusion.

For actual large ordinary bases above `T`, a naïve support count may ignore `D` and use `k₀=max{u:(T+1)^(2u)≤B/(XQ)}`. The refined count separates their supports:

* All primes dividing `D` have joint abundance at most `R/(R−b)` where `b=max{u:R^u≤D}`, since `D` has at most `b` distinct prime factors.
* After paying `XDQ` and the exact selected small support mass `M₀`, every other large ordinary base spends at least `(T+1)^2` in **disjoint** mass. With the analogous exact count `k₁` its ordinary abundance is at most `T/(T−k₁)`.
* The Euler abundance is at most `Q/(Q−1)`. The code uses the smaller of the refined and naïve rigorous large-tail bounds. The rational product bound follows from `∏(1−δ_i)≥1−Σδ_i`.

The two [factor hints](SmallFactors.json), `13097927|σ(3^36)` and `6038099|σ(43^10)`, are rechecked with deterministic primality and exact full multiplicity; all other used valuations come from a deterministic prime sieve and exact trial division (or a certified small residual prime). Unidentified factors are simply omitted from lower obligations. The cold [small-owner verifier](SmallBudget.py) proves `K=10^72` with 79,624 reached nodes and largest free prime 9,137 (node count refers to the integrated cofactor test), versus the historical `K=10^56`. Differences from the old named large/ordinary premium are deliberate: this is a *bare product of small ordinary input powers*, not a return-adjusted premium, and is never multiplied with another charge against the same supports.

## 2. Transfer to complete cofactor windows

The frozen [upgraded supplier census](../../GeminiMorning2400/Key31x268/Verify31x268.py#L432-L489) underlies both sides of the comparison. Its algebra is unchanged: large `q` must have an internal supplier `r^h`; an odd order `d | h+1` yields `r≥⌊(Q−1)^(1/φ(d))⌋`; it prices the supplier's exponent beyond its paid block multiplicity `c` and the non-square block complement. The small-owner mass is disjoint from the supplier, rough block completion, exterior Euler row, and the fixed components. The new `K` therefore substitutes for the old `10^56`, not multiplies it. On the **same** `Q=10^580` this shrinks the conservative cofactor window set from **29 to 11**; the code verifies inclusion and coordinatewise shrinkage. The previous `13·10^580` certificate at the weaker mass had 27 windows, and these counts are not subtracted to infer coverage.

Each retained key `(ℓ,c,a)` asks whether `Z∈{A,C}` admits `Z=r^c y^a`, `r,y≥R`, `r≡y≡1 mod2ℓ`, with `y≤U`. This includes the widened synthetic cofactor identities from the original squarefree upgrade. Checking the `y` direction enumerates the entire `[R,U]` and requires `Z/y^a` to be a `c`th power modulo each filter prime. The alternative `r` direction independently computes the necessary interval `[ceil((ceil(Z/U^a))^(1/c)), floor((Z/R^a)^(1/c))]` and exchanges the two powers. A failed search **budget** in one direction is only an implementation result; for the three `(269,26/30/34,1)` windows the fallback instead closes the full cofactor interval in the original direction, without relying on the budget denial or an old looser cutoff. CRT filters all use necessary power-residue conditions, and any surviving integer is tested for exact divisibility. The [receipt](Budget72Q580.json) records both the reached scopes and all 11 strict complete checks.

## 3. Matched grid and replay

The [matched grid test](Grid.py) keeps the frozen `4001` short-window policy at both cutoffs (and explicitly subtracts the 166 previously replayed wide coordinates). It evaluates every changed eligible old-or-new short interval, and mutually exclusive changed scopes are counted once. In the [receipt](GridQ580.json), 68 windows shorten but all 68 were already excluded; no formerly long window crosses the short threshold. The published 23,881 residual therefore remains unchanged under this matched test. It is not a claim about a deeper scan or remaining linear axes.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Cofactor.py --compare Research/ExactPricing2400/LinearPilot/Budget72Q580.json
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Grid.py --compare Research/ExactPricing2400/LinearPilot/GridQ580.json
```

For the stronger endpoint, the same two factor hints prove that the small-owner mass is strictly greater than `10^74` (124,458 nodes). At `Q=10^579` the same-threshold census shrinks **32→9**, all nine windows close, and the [matched grid](GridQ579.json) still changes zero complete coordinates. Replays:

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Cofactor.py --exponent 579 --budget 74 --compare Research/ExactPricing2400/LinearPilot/Budget74Q579.json
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Grid.py --exponent 579 --compare Research/ExactPricing2400/LinearPilot/GridQ579.json
```

At `Q=10^578` the same budget proof has the same 124,458 reached nodes, the historical census shrinks **37→12**, and all 12 close. The largest exact CRT join is for `(269,11,2)`: 199,517,518 pairs in the primary interval and zero full-filter survivors, in 155 s for the window on the research host. The [complete certificate](Budget74Q578.json) and [matched grid](GridQ578.json) witness the sharper cutoff and six distinct closures (baseline residual 23,881→23,875 before merging another wide-band packet). Replays:

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Cofactor.py --exponent 578 --budget 74 --compare Research/ExactPricing2400/LinearPilot/Budget74Q578.json
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Grid.py --exponent 578 --compare Research/ExactPricing2400/LinearPilot/GridQ578.json
```

At `Q=10^577`, `K=10^74` reduces the census **42→18**. All 18 close; `(269,11,2)` requires 403,206,283 primary CRT pairs and no full-filter survivor exists. The [strict cutoff certificate](Budget74Q577.json) and [matched grid](GridQ577.json) record 40 new coordinates versus the frozen baseline, before any wider-band union.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Cofactor.py --exponent 577 --budget 74 --compare Research/ExactPricing2400/LinearPilot/Budget74Q577.json
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Grid.py --exponent 577 --compare Research/ExactPricing2400/LinearPilot/GridQ577.json
```

At `Q=5·10^576`, the same `K=10^74` reduces the census **42→19**. All 19 close, including 498,328,102 primary pairs and zero final survivors in `(269,11,2)`. The [strict cutoff certificate](Budget74Q5e576.json) and [matched grid](GridQ5e576.json) record 52 new coordinates versus the frozen baseline, before merging wider bands.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Cofactor.py --factor 5 --exponent 576 --budget 74 --compare Research/ExactPricing2400/LinearPilot/Budget74Q5e576.json
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Grid.py --factor 5 --exponent 576 --compare Research/ExactPricing2400/LinearPilot/GridQ5e576.json
```

## 4. Exact odd-multiplicity completion

[OddCompletion.py](OddCompletion.py) refines the frozen fallback when a nonsquare cofactor `y=Z/r^c` has odd `c` and its raw bound is between `R^3` and `R^4`. It re-enumerates **every** supplier `(h,d)` entering that key. If any source allows `y≥R^4` the fallback is retained. Otherwise `Ω(y)≤3` and all nonsquares are covered by three disjoint shapes:

* **Squarefree `y`:** its odd kernel is the whole `y`. The historical exact increment becomes `LQKR·Z·r^(h−2c)≤B`. Apply it separately to each source (when the exponent of `r` is negative use an exact integer lower root).
* **`y=p³`:** the odd kernel is `p`. Check `p≤ min(⌊U_raw^(1/3)⌋,⌊B/(LQKR·r_min^(h−c))⌋)` by the ordinary exact `(ℓ,c,3)` join.
* **`y=p²s` with `p≠s`:** the odd kernel is `s`. Then `s` divides `Z`, is a prime `1 mod 2ℓ`, and is at most `min(⌊U_raw/R²⌋,⌊B/(LQKR·r_min^(h−c))⌋)`. The segmented exact progression sieve removes only composites by factors up to `⌊√upper⌋`, checks all remaining primes by actual divisibility, and treats a real divisor as a hard replay failure. Neither the proof nor the sieve assumes the entire block is squarefree.

For example, at `Q=10^576`, `K=10^75`, the sole widened odd fallback is `(269,29,1)`, originating from `(h,d)=(46,47)`. There are no admissible squarefree candidates, the bound on `s` is 114,728,564,342 (2,163,742 exact prime divisibility checks), and the cubical branch bounds `p` by 104,686,461,306 (11 primary CRT pairs, no full-filter survivor). All 19 refined windows close, certifying **`q<10^576`**. The historical `10^56` census at this same cutoff has 43 windows, versus 19 at `10^75`; the exact small-owner DFS uses the same two hints and reaches 167,821 nodes. The largest remaining standard join `(269,11,2)` checks 814,882,476 primary pairs with zero full-filter survivors. The [strict proof receipt](Budget75Q576.json) records all 19 successful joins, and the [matched grid receipt](GridQ576.json) records 77 complete coordinates, including all previously listed matched closures. Wider bands require a set union, not addition.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/OddCompletion.py --compare Research/ExactPricing2400/LinearPilot/Budget75Q576.json
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Grid.py --exponent 576 --compare Research/ExactPricing2400/LinearPilot/GridQ576.json
```

### Further cutoff tests with the same K75 budget

At `Q=10^575`, the original census has 47 windows; the `10^75` mass assumption leaves 23. The two widened nonsquare branches have `c=25` and `c=29`: the squarefree bounds are both empty, and the `p²s` branches close after 49,271,671 and 55,281,004 exact prime divisor trials. The two cube branches close by complete CRT, as do all other bins. The largest `(269,11,2)` and `(269,17,2)` joins contain 1,646,853,880 and 309,889,658 primary CRT pairs respectively, with zero remaining after all filters. The complete [cutoff receipt](Budget75Q575.json) is identical as a parsed object in the standard and compiled exact runs. The [matched short test](GridQ575.json) finds 111 coordinates newly excluded versus the 23,881-open historical baseline, including the 77 at `10^576`; wider-band counts are unioned separately.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/OddCompletion.py --exponent 575 --compare Research/ExactPricing2400/LinearPilot/Budget75Q575.json
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/Grid.py --exponent 575 --compare Research/ExactPricing2400/LinearPilot/GridQ575.json
```

The earlier checkpoints are standard-library/no factor-bank exact replays. An optional accelerated equivalent uses [the frozen C++17 indexed join](../../Dec02Frontier2400/FastJoinDouble31.cpp) with [the two exact residue plans](SpeedJoin.py). Compile the source with `g++ -O3 -std=c++17` and pass the resulting local executable using `OddCompletion.py --fast /path/to/executable --compare ...`; Python still constructs and verifies all residue filters and exact divisibility of every survivor. At `Q=10^576` the accelerated run matched every field of the pure-Python receipt (102 s on the research host).

```sh
g++ -O3 -std=c++17 Research/Dec02Frontier2400/FastJoinDouble31.cpp -o /tmp/pricing-linear-join
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/OddCompletion.py --fast /tmp/pricing-linear-join --exponent 575 --compare Research/ExactPricing2400/LinearPilot/Budget75Q575.json
``` [FindBudget.py](FindBudget.py) is only a SymPy discovery aid for supplying factors when the proof hits an honest unknown. No result here closes `(31,268)`, another key, or any shard.
