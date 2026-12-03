# A one-fifth reserve on *every* ordinary owner in A and C

In the same canonical `(31,268),3229^102` setting as [the 1/7 theorem](FullReserve7.md), let ordinary `r^h` have `c=v_r(AC)>0` and true joint return `m=31^a3229^b`. Then

```
r^(h−c/5) ≥ m^(39/20).
```

There is no upper truncation on `m` other than its actual return capacity. In particular an exterior Euler prime leaves **all** `D^(1/5)` reserved while these ordinary rows pay for their returns. This gains a factor `D^(3/40)` over the former `1/8`. An internal *supplier* of the exterior Euler prime is an ordinary owner and must keep its `c/5` contribution: do not count it twice.

**Heights at least four.** Use the four proved cases `m≤K r^v` with `(K,v,h_min)` respectively `(31,0,4)`, `(62,2,8)`, `(31²,1,4)`, `(2·31²,3,14)`, as [derived by prime order and corrected index](MixedReserve.md). `c≤h`, and in each case `20·4·h_min−195v>0`, `R^(20·4·h_min−195v)>K^195`. This is the one-fifth bound.

**Squares.** Here `c=1,2` and `r^c|Z` in one of the coprime blocks `Z`. With the compulsory second rough factor `r^c R≤Z`. Enumerate exact `(a,b)` throughout `0..268 × 0..101`, using the previously proved [cubic caps](ReserveComparison.md) and all corresponding CRT progressions of order three. Remove the original [one-eighth](../../Dec02Frontier2400/Reserve8Proof.md) range, not any unverified newer bound. Remaining deficient integers satisfy `r^(20(16−c))≥m^312`, `r^(20(10−c))<m^195`. The first weak inequality includes the exact correct endpoint; the latter is strict. The [new cold checker](FullReserve5.py) computes both bounds with integer roots and checks the complete index partition.

**Power-divisor short polynomial.** Write a candidate `r=s x+r0`, with `gcd(s,Z)=1`. Center `x=t+w`; set `b=t+r0·s^{-1} mod Z`. Since `r|Z`, `r|(w+b)` at a genuine solution. Fix a small short-vector level `u` and dimension `d>u`; for `j=0,…,d−1`, put `g=min(j,u)`. Use rows `Z^ceil((u−g)/c) (w+b)^g w^(j−g)`. At a solution every row value is divisible by `r^u`: combine `r^c|Z` and `c·ceil((u−g)/c)+g≥u`. Therefore an integer combination whose coefficient norm on the window is strictly less than the smallest permitted `r^u` must vanish at every solution. [Membership and integer root verifier](PowerDivisor.py) checks all coefficients, the strict norm, full roots and final divisibility by `r^c`. Discovery uses floating estimates and LLL only to select vectors: neither is accepted as evidence. Short reciprocal intervals check `Z/k` is actually a perfect `c`th power; there is no assumption that it is.

| Block | Nonempty CRT intervals | Require polynomial packets | Subwindows | Direct/reciprocal divisions |
|---|---:|---:|---:|---:|
| [A](FullReserve5-269.json.gz) | 12,113 | 7,292 | 7,670 | 129,466,119 |
| [C](FullReserve5-103.json.gz) | 9,931 | 5,576 | 5,842 | 122,471,896 |

Run `python -I -S -B -X int_max_str_digits=0 Research/Dec04Frontier2400/HighBlocks/FullReserve5.py`. Testing from a clean tree does not require FLINT, GMP, a prime database, or any untracked discovery artifacts. This is not an entire Euler layer or key closure.
