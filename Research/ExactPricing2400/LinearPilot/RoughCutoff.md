# Strict Euler endpoints from certified block roughness

For the same canonical `(31,268),3229^102` fiber with `N≤10^2400`, the [strict cutoff certificate](Budget75Q573.json) proves **`q<10^573`**. It uses the [same two exact small-owner factors and abundance search](Proof.md) as the prior [strict `5·10^574` endpoint](Below575.md). Every core prerequisite remains conditional on this fiber; the endpoint is not a closure of the key.

The two historical cyclotomic blocks `A=Φ269(31)/3229`, `C=Φ103(3229)` were each known rough above `10^11`. For a prime `p` dividing such a block, either `p` is its cyclotomic index (neither exceptional prime divides its block), or the multiplicative order of the fixed base modulo `p` is the prime index `ℓ`, so `p≡1 mod 2ℓ`. The [exact progression algorithm](RoughReplay.md) tests all such primes in `A` in the interval `[10^11+1,5·10^12−1]`, comprising 646,176,364 divisibility trials without a divisor. The stronger lower bound enters the A-supplier/cofactor computation only after this verification. The original-floor `C` census is empty at `Q=10^573`, `K=10^75`, so no strengthened claim about C is necessary. The standard small-owner proof remains unchanged, using conservative old block roughness and reaching 167,821 nodes. A separate [both-block run](Budget75Q573Both.json) also checks all 1,697,759,404 primes in the C progression, and returns the same 17 window records; the receipts differ only by that extra trial count.

For the same Q, the original roughness and `10^75` small-owner budget yield 25 windows, but the exact improved floor and same budget yield 17; in particular the very wide odd `c=25,29` fallback windows vanish rather than becoming heuristic certificates. Of the 17 complete remaining joins, `(269,11,2)` has 6,725,979,800 primary CRT pairs. Two survive all residue filters, `53209057295810906059067` and `80974642253171347795147`; the square of neither divides `A`. `(269,17,2)` has 1,254,146,712 primary CRT pairs and zero survivors. All 17 are closed.

```sh
g++ -O3 -std=c++17 Research/Dec02Frontier2400/FastJoinDouble31.cpp -o /tmp/pricing-linear-join
g++ -O3 -std=c++17 Research/ExactPricing2400/LinearPilot/RoughProgression.cpp -o /tmp/pricing-rough
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/RoughnessPilot.py --only-A --join /tmp/pricing-linear-join --scanner /tmp/pricing-rough --factor 1 --exponent 573 --rough 5000000000000 --compare Research/ExactPricing2400/LinearPilot/Budget75Q573.json
```

## Stronger endpoint at 10^572

At `Q=10^572` the full original-floor C census with `K=10^75` is again empty. The [canonical A-only receipt](Budget75Q572.json) strengthens the exact A roughness floor to `7.9·10^12`, testing all 1,013,173,907 eligible trial primes in `[10^11+1,7.9·10^12−1]` with no divisor. The identical small-owner proof has 167,821 nodes. All 15 narrowed windows belong to A and close; the hardened verifier checks each checked interval starts at or above its certified roughness floor. The two largest joins have 13,592,944,642 and 2,522,989,267 primary pairs, respectively. In `(269,11,2)` two full residue survivors fail exact square-divisibility; in `(269,17,2)` none survive. This proves **`q<10^572`** in the same fiber. Its [matched grid](GridQ572.json) has 218 short coordinates newly closed versus the frozen 23,881-open baseline (35 more than at `10^573`), leaving 23,663 before union with wider intervals.

```sh
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/RoughnessPilot.py --only-A --join /tmp/pricing-linear-join --scanner /tmp/pricing-rough --factor 1 --exponent 572 --rough 7900000000000 --compare Research/ExactPricing2400/LinearPilot/Budget75Q572.json
```

At `10^573`, the canonical `--only-A` route retains the original bounded source census for C, which is empty at this Q and K. It refines only A cases and certifies separately that all checked intervals start at or above the actual A roughness floor. Omitting `--only-A` replays the supplementary both-block receipt instead. The independently replayed [matched grid](GridQ573.json) has 183 new short coordinates versus the frozen 23,881-open baseline, leaving 23,698 before set-union with wider intervals.