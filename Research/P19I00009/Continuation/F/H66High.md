# f12/h66: six high mandatory-owner exclusions

The [scoped checker](H66High.py) authenticates the original compulsory prime `P=854308671269` at unpaid valuation one. Its exact spectrum is `[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32]`; raw affordability breaks at 66. This is not a whole-cell claim.

| Exact height | Verified method | Strict price or reserve decimal floor |
|---:|---|---:|
| 25 | Fixed Euler; all other rows ordinary | 3307 |
| 26 | Named/nonlinear comparison, zero interior and exterior windows | 3330 |
| 28 | Named/nonlinear comparison, zero interior and exterior windows | 3357 |
| 29 | Exact named input reserve with Euler already fixed | 2435 |
| 30 | Named/nonlinear comparison, zero interior and exterior windows | 3425 |
| 32 | Exact named input reserve over all named/exterior Euler placements | 2431 |

For the reserve, the exact unpaid valuation is already counted in `D`; the cheapest feasible even and Euler top-ups are computed separately for each named owner. The global reserve minimizes over every permitted placement of the one Euler prime (or no named Euler prime), retaining the full `XD` baseline. At fixed Euler height 29 all named rows must be ordinary. For the price only the four largest remaining heights after reserve are screened. The first serial run completed within the 103-second process cap and did not need factor discovery, long CRT sweeps, or aggregate replay.

## Stage entrance: exact height-one Euler cut plus high cover

The [stage checker](H66Stage.py) independently recomputes the fixed-Euler height-one price as a reduced rational `n/d`. It verifies `d>0`, `n>10^2400·d`, and `10^2421·d≤n<10^2422·d`; `n` has 2422 digits and `d=1`. The SHA-256 of the ASCII `n/d` (no newline) is `1dbbe68b2813c3fca6a822805516f71bdbe044d22695ae0797ce8c35b2186ca3`. This is the same height-one result as the [original probe](Probe.py), not a separate cut. The stage checker then cold-replays the six high branches and reconciles all seven disjoint cuts against the exact original spectrum. **17 heights remain:** `2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24`. The h66 cell remains open.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H66Stage.py --check
```

The standalone high-only command is:

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/Continuation/F/H66High.py
```
