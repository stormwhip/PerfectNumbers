# f12/h26 named-prime price and exact residual (open)

The follow-up to the [complete secondary factor certificate](H26Factors.md) pays every prime of `σ(130027^26)` explicitly, with no h6 support bans. [H26Price.py](H26Price.py) independently reconstructs exact affine return windows using integer arithmetic, the two-target stock rebate calculation and compulsory ordinary owner minima. The only anonymous forced output is the peeled coprime `Φ13(T)` block. The no-ban product bound at this low cell is too small for the high-cell strategy.

| Layer | Checked result |
|---|---|
| Two named receivers | Gaps `(11,25)`, 12 named owners; raw rational price floor 2039. Named Euler or nonlinear envelope floor 2023, **not discharged**. |
| Internal linear Euler | Only the anonymous `Φ13(T)` block can contain an unlisted base. Its powers and complementary divisor satisfy exact CRT with moduli `52M` and `26M`. The coarse projection has 116 coordinates; 62 direct/reciprocal steps remove one, leaving 115 long ranges. None is claimed to contain a viable prime. |
| Exterior linear Euler | 312 Euler coordinates in the exact retained union: 228 have a named ordinary emitter in the relaxed model, 303 a free anonymous emitter, and 312 a same-block anonymous emitter; roles overlap. Exact relaxed shape counts (not coordinate counts) are 88,559 / 27,284 / 27,378. |
| Transfer check | The single CRT representative guard `r<H` holds for zero same-block shapes. The shortest global odd-multiplier upper bound has 180 digits, and the longest has 423 digits; zero coordinates fit the 4095 finite scan. |

The exterior split pays the minimum exact named top-ups and, for a free emitter, the whole anonymous block and its parity top-up. For a same-block emitter it does not pre-charge any potentially shared block factor. A named emitter is instead handled via its exact column, replacing that owner's minimum once. These are relaxations; none of the residual counts is a claim of possible actual numbers.

The [compressed exact receipt](H26PriceReceipt.json.gz) records each remaining coordinate, its role-specific odd upper endpoints and the internal direct/reciprocal interval sizes. It was cold produced in **612.75 s**, exit zero. No branch or cell closure credit is claimed.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/F/H26Price.py --check
```
