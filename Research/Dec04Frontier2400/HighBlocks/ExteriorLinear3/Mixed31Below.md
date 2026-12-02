# A lower analytic cutoff for emitter return exactly 31

Use exactly the [mixed emitter-return hypotheses](Mixed31.md): `q∥N` exterior to `DX`, actual Euler return `M=1`, unique exterior ordinary emitter `r^h` with prime `r≤10^8`, and actual emitter return `K=31` (valuation exactly one at 31, zero at 3229). Then **`q<181184933103145455009059960`**. This replaces the previous cutoff for this subcase only. No satellite charges or emitter-height cap are needed.

Let `w=W₃₁` from the same disjoint budget, and put `Q=1+floor(sqrt(3w/930))`. If `q≥Q`, the full emitter output `σ(r^h)=cq` satisfies `c<465` because `σ(r^h)<3r^h/2≤3w/(2q)`. The odd integer `c` is a multiple of 31, with `v₃₁(c)=1` since `q>31`. Bans 7, 11 and 19 leave exactly `31,93,155,279,403`. The `c=31` case is ruled out by the length argument of the prior proof, which works at this lower endpoint as well: the composite output 488281 and the length-three upper bound are below `Q`, the length-five residue is impossible, and `Q·31^30>w`.

Write `n=h+1`. If `n` is composite and a prime `ℓ` divides `n`, then

```
σ(r^h)/Φ_ℓ(r) = 1 + r^ℓ + … + r^{n−ℓ} ≥ 1+3³+3⁶ = 757 > c.
```

Thus `q` cannot divide `Φ_ℓ(r)`, because the complementary factor would then divide `c`. It follows that **`Φ_ℓ(r)|c` for every prime `ℓ|n`**. This holds even when `n` is a prime power; it does not rely on distinct prime divisors of the length.

* **`c=93` or `279`:** Since 3 divides the output of an odd length, necessarily `r≡1 mod3` and `3|n`. Prime length 3 cannot emit `q≥Q` from `r≤10^8`. For composite length, the only admissible prime base with `Φ₃(r)|c` is 5 (check `r²<c`), incompatible with `r≡1 mod3`.
* **`c=155`:** Since the only odd order modulo 5 is 1, `r≡1 mod5` and `5|n`. Prime length 5 is impossible, since `Φ₅(r)≡1 mod4` but `155q≡3 mod4`. For composite length, `r≥11` and `Φ₅(11)>155`, contradicting the divisor condition.
* **`c=403`:** The factor 13 forces either `13|n` (if `r≡1 mod13`) or `3|n` (the only nontrivial odd order modulo 13 divides 3). For prime length, requiring 31 in the same output restricts it to `3,5,31`, so only 3 is common and its size fails. For composite length, `13|n` contradicts `Φ₁₃(3)>403`; otherwise `Φ₃(r)|403` forces `r=3` or 5. At base 3, `3^15≡−1 mod31`, so its order modulo 31 is even and 31 cannot divide the output. At base 5, `5²≡−1 mod13`, so 13 cannot divide the output.

The [arithmetic replay](Mixed31Below.py) checks the endpoint, cofactor support, tiny divisor tests, and modular contradictions. Only the exact emitter and existing reserve enter the budget.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Mixed31Below.py
```
