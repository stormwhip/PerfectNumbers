# h72 primary height two: further secondary-height exclusions

[H72V2High.py](H72V2High.py) starts with the [exact compulsory-owner split](H72V2Split.md) at `Q=40043070799`. It reconstructs each tested child's fixed input `X`, output and demand `D`. Since `gcd(X,D)=1`, for each certified compulsory `p` with demand multiplicity `c` every exact height `e` must satisfy `X·D·p^(e−c)≤10^2400`. The verifier checks the entire individually affordable range against Euler parity and exact fixed-receiver consumption. If no role is possible at any mandatory prime, the child is excluded. Otherwise, charging each named prime's least permissible top-up, with at most one Euler prime, gives a separate reserve bound before generic pricing.

* **32:** Exact demand requires both `4024507` and `4737847` to occur, each with multiplicity at least 1. Both primes are `3 mod 4`; an exponent of 1 is impossible. The exact fixed/demand product makes exponent 2 unaffordable for each independently, and larger exponents only increase the required input. This direct contradiction does not rely on the inconclusive price result in the earlier packet.
* **26 and 24:** No direct mass contradiction; exact generic three-target pricing excludes them, with decimal floors `(2816,2612)` and `(2803,2599)` respectively. The verifier compares the rational bounds directly against `10^2400`.

The separate bounded `--middle` pass applied the same exact reserve and pricing routines to three further children. The direct reserve alone does not close them; strict pricing closes all three without supplying any new factors of their output rows.

| Exact secondary height | Decimal floors of price bounds |
|---:|---:|
| 22 | (2771, 2567) |
| 20 | (2752, 2536) |
| 18 | (2725, 2463) |

The bounded `--lower` pass also closes height **16**, with strict price floors `(2709,2408)`. The corresponding linear bounds at 14, 12 and 10 are only 2364, 2283 and 2248; these are not claimed as exclusions.

Together with the separately replayed heights 28 and 30, the remaining exact secondary heights are `{2,4,6,8,10,12,14}`. Neither primary height 2 nor the complete h72 cell is closed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2High.py
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2High.py --middle
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/B/H72V2High.py --lower
```
