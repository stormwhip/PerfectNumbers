# h60 sole primary V2: secondary heights 6 and 16 excluded with a prepaid rebate bank

The [checker](Tight60.py) uses the original exact h60 seed with `v_854308671269=2` and the authenticated compulsory `Q=40043070799` at exact `v_Q=6` or `16`. It only invokes the new method for states in the exact residual of the [previous 14-height cut](Part60V2.md).

The exact named owners are peeled out of `D`; the remaining cyclotomic blocks are reconstructed with verified full product and pairwise coprimality. For an anonymous row `r^e`, all mandatory factors of `D` apart from the powers of `r` are paid in disjoint rows. If `r|D`, its entire prepaid power is in at most one unnamed block. Let `Zmax` be the largest such block, or 1 if none. Thus `r^e ≤ B/[X(D/Zmax)]` for every anonymous row, including an Euler row; the anonymous rebate candidates can be enumerated under this stronger cap. For a concrete candidate `r`, the bank also checks the possibly tighter cap `B/[X(D/r^v_r(D))]`. [TightBank.py](TightBank.py) implements the same two-layer low/high order cover and exact price as the inherited bank, but with these justified caps. [PrimeFilter.py](PrimeFilter.py) rejects some more composite lift bases using small primes and a strong base-2 test; a pass is never an assertion of primality.

Pricing all four receivers `(T,130027,854308671269,Q)` excludes named/nonlinear and interior Euler, and both named/free exterior emitter roles are empty. Exterior compulsory-carrier projections at indices 13 and 61 have 748,708 and 129,419 pairs; after exact envelope, CRT, and reciprocal interval checks, 22,271 and 8,614 CRT steps are exhausted, with no open divisor window.

At height 16, the same four-target price leaves no possible interior or exterior linear Euler role, and the three compulsory carriers (indices 13, 61, 17) already have zero pairs at projection.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/B/Part60Tight.py --check
```

This [combined checker](Part60Tight.py) excludes `v_Q=6,16` under the sole h60 primary height 2. Against the independently replayed earlier cuts the exact residual is **`v_Q∈{2,4,8}`**. It is not a whole second-cell exclusion.
