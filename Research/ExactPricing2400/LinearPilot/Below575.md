# Exterior endpoint below 10^575

The [published strict `q<10^575` proof](Proof.md) uses the same canonical `(31,268),3229^102` fiber and the same two small-supplier factor hints. All statements here are conditional on that fixed fiber, its bans, and `N≤10^2400`.

At `Q=5·10^574`, `K=10^75` leaves 23 tightened cofactor windows, all closed in the accelerated exact [receipt](Budget75Q5e574.json). The `p²s` divisor scans make 146,294,601 and 92,181,186 exact prime divisions on the two source bins. The largest `(269,11,2)` and `(269,17,2)` joins have respectively 2,035,325,391 and 382,463,554 primary CRT pairs and no full-filter survivors. The Python wrapper constructs and checks each residue class, and tests every reported candidate for exact divisibility; the existing C++17 implementation covers both integer-wrap cases in the measured interval. The optional backend exactly reproduced every field of the standard-library `10^576` and `10^575` cutoff receipts. A synthetic true divisor on its allowed progression was also detected rather than excluded. A second full `5·10^574` run, independently compiled with `-O2` rather than `-O3`, matched every field of the frozen receipt (699 s on the research host). The whole-fiber statement obtained is a strict upper bound, not the exclusion of either coordinate axis or any root key.

```sh
g++ -O2 -std=c++17 Research/Dec02Frontier2400/FastJoinDouble31.cpp -o /tmp/pricing-linear-join
python -I -S -B -X int_max_str_digits=0 Research/ExactPricing2400/LinearPilot/OddCompletion.py --fast /tmp/pricing-linear-join --factor 5 --exponent 574 --compare Research/ExactPricing2400/LinearPilot/Budget75Q5e574.json
```

The [matched grid receipt](GridQ5e574.json) has 121 distinct new double-positive coordinates versus the published 23,881-open baseline, including all 111 at `10^575`; the matched-only residual is 23,760. A smaller cutoff is not itself a new grid closure. Any combined count must set-union these coordinates with independently replayed wide bands.
