# Independently certified roughness floors and strict uniform cutoff

In the fixed canonical `(31,268),3229^102` fiber with `N≤10^2400`, the [uniform both-block receipt](Budget75Q573Both.json) proves **`q<10^573`**. It uses the same [exact small-owner mass bound](Proof.md) as the earlier [uniform historical-floor endpoint](Below575.md). Neither statement closes the key.

For a prime divisor of `A=Φ269(31)/3229` or `C=Φ103(3229)`, either the prime is the cyclotomic index (excluded by exact divisibility), or its order is that prime index `ℓ`, so it is `1 mod 2ℓ`. The [exact progression scan](RoughReplay.md) tests 646,176,364 primes in A and 1,697,759,404 in C from `10^11+1` through `5·10^12−1`, without a divisor. With both floors at `5·10^12`, all 17 cofactor windows close. The two largest CRT joins have 6,725,979,800 and 1,254,146,712 primary pairs respectively; there are two exact nondivisors in the first and no full-filter survivors in the second.

```sh
g++ -O3 -std=c++17 Research/Dec02Frontier2400/FastJoinDouble31.cpp -o /tmp/pricing-linear-join
g++ -O3 -std=c++17 Research/ExactPricing2400/LinearPilot/RoughProgression.cpp -o /tmp/pricing-rough
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/RoughnessPilot.py --join /tmp/pricing-linear-join --scanner /tmp/pricing-rough --factor 1 --exponent 573 --rough 5000000000000 --compare Research/ExactPricing2400/LinearPilot/Budget75Q573Both.json
```

## Scope correction: supplying-block floor differs from opposite parity floor

The [old A-only `10^572` receipt](Budget75Q572.json) contains a valid **roughness scan only**: A's floor is `7.9·10^12`, after 1,013,173,907 exact divisions. Its cutoff and the [old A-only `10^573` receipt](Budget75Q573.json) are withdrawn as proofs: the supplier census incorrectly used A's higher floor also for the opposite nonsquare C block's parity top-up. An empty C supplier census does not remove this C top-up from the A-supplier budget. For a safe use of the unchanged uniform helper, put `K_A=⌊K R_C/R_A⌋` in **every** A census, refinement, and analytic supplier bound. The same-block powers and interval floors remain `R_A`; the sole opposite-block factor is then relaxed since `K_A R_A≤K R_C`. The true mass proof and the original-floor C census still use `K`. Uniform `R_A=R_C` proofs are unchanged.

The [matched `10^573` short grid](GridQ573.json) is based on the uniform both-block receipt and has 183 newly excluded short coordinates. Any `10^572` or lower matched grid is usable only after an independently justified endpoint at least as strong; the old A-only receipt does not provide that endpoint.
