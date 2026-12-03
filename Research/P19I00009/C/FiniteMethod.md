# Complete finite multipliers in the f18/h48 exterior Euler branch

The [exterior classification](Linear.py) is required first, and must be replayed (`--check 48`). An exterior linear Euler prime cannot divide any fixed input/output, and the verified recipient bounds supply complete odd multiplier windows for `q=2T^j S^v k−1`, using [the initial windows](Exterior48.py) or [the 150-window refinement](../D/Exterior48.py). The [driver](Exterior48Finite.py) regenerates and binds its exact input intervals before running the [GMP checker](Exterior48Windows.cpp); `--discovery-windows` is deliberately not acceptance.

Within a scanned window, a sieve certifies composite progression members by trial-derived prime divisors, and failed base-2 Fermat tests certify compositeness. A pass remains a candidate, never proof of primality. A prime q would have an ordinary emitting row `r^h` with `q∣σ(r^h)` because all three fixed rows supply no q and its own row cannot supply q. Write `X` for the fixed input product, `D` for the remaining fixed odd output, `Z_i` for individual fixed outputs, and `q0` for the inclusive lower bound in the window. All three guards are checked:

* `2 X D q0² ≥ 3B` implies the emitter base r must divide D: otherwise `r^h>2q/3` and `XD·q·r^h>B`. This argument uses the exterior condition on both q and r in this case; it never pays r twice.
* `q0²>max Z_i` and `q0>max gcd(Z_i,Z_j)` ensure a base `r≥q≥q0` can occur in D only once across all fixed outputs. Since r would be ordinary, `r^h` needs at least an additional factor r above D, and then `N≥XD·q·r≥XD·q²>B`. Thus `r<q`.
* The nontrivial order d of r mod q is an odd divisor of both `q−1` and `h+1` (r is strictly between 1 and q). All affordable d satisfy `3^(d−1)≤B/(Xq)`. If q were prime, a verified element of exact order d generates all possibilities by its coprime powers. `r` must be odd, divide D, be outside the fixed rows, and satisfy `r^(d−1)≤B/(Xq)`. Failure to find a generator is unresolved, not an exclusion.

If confinement does not hold, any Fermat pass in that window is unresolved. The first 16 complete windows, derived from the 204-window baseline with `--max-width 800000`, had 465,673 odd multipliers, of which 1,021 passed Fermat after range, divisibility and exterior tests. None had an admissible emitter. All 16 coordinates are already absent in the stronger 150-window price receipt, so the two effects must not be added. The same width cap on the 150-window input verifies 21 distinct new exclusions after 534,590 odd multipliers and 1,056 Fermat passes; none of those had an admissible emitter. An extended width of 2,000,000 includes two more windows `(7,46)` and `(10,21)` with 1,206,877 additional odd multipliers and 2,154 additional Fermat passes; both windows are empty. [Exact remaining coordinates and replay counts](Exterior48FiniteReceipt.json): **127**, still OPEN.

```sh
python3 -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Linear.py --check 48
python3 -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48Finite.py --max-width 800000
python3 -I -S -B -X int_max_str_digits=0 Research/P19I00009/C/Exterior48Finite.py --max-width 2000000 --extra-owner --compare Research/P19I00009/C/Exterior48FiniteReceipt.json
```
