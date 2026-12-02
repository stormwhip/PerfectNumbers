# q^12 levels (23,10), (24,10) by a moving Euler multiplier bound

In the frozen exterior linear Euler case, write `π=2m t−1`, where `m=19^a q^j` and `t` is positive odd, coprime to `19q`. From the previously verified roughness reserve `R+1=1,023,003,350,462`, the [internal emitter intervals](JointProof.md) require `k=h−v_r(Z)=2`, `c=v_r(Z)=4` at `(a,j)=(23,10),(24,10)`. The outside-emitter option is already impossible for both levels. The emitter's ordinary exact exponent is `h=6`, and its prime base is not Euler.

## Bounds depending on the actual Euler multiplier

Let `π0` be any lower bound for the actual `π`. With `W=q^13`, `Y=q^j`, `H=max(1,W/π0)`, and `cap=floor(10^2400/(X·Z·π0·(R+1)))`, the same balanced-emitter identities give the necessary bounds

```text
r ≥ ceil(Y/(H·cap))−2,
r ≤ 1+floor(W/(Y−3H·cap/2))     if the denominator is positive,
r^k ≤ cap,
r^c ≤ Z,
r^(c+k) > 2·π0/3.
```

All bounds use exact integers/rationals; `cap=0` is immediately impossible. As `π0` grows, `H` and `cap` are nonincreasing, the necessary lower limits are nondecreasing, and every upper limit is nonincreasing. Thus when setting `π0=2m t0−1` empties the interval, *every* multiplier `t≥t0` is excluded. At levels `(24,10)` and `(23,10)` the last nonempty multipliers are 18 and 360, respectively, in this conservative interval test. Nonempty windows are not asserted realizable.

Since `π | σ(r^6)=Φ7(r)` and `π>7`, `r` has order 7 modulo `π`, so `π≡1 mod14`. Exhaust the odd multipliers in the exact truncated finite windows, requiring this congruence and `gcd(t,19q)=1`. All 26 remaining integers `π` (1 at a=24 and 25 at a=23) fail Fermat base 2, proving composite. No primality heuristic or new factorization is used.

## Replay and exact scope

After [the trillion prime sieve](<Q12PrimeExtensionProof.md>) and earlier frozen levels have independently passed, run:

```text
python -I -S -B -X int_max_str_digits=0 VerifyQ12Shifted.py --repo <frozen-checkout>
```

Only [VerifyQ12Shifted.py](<VerifyQ12Shifted.py>) and [Q12Shifted.py](<Q12Shifted.py>) are new proof code. The total becomes **18 exclusions of 222**, now `a=23,…,40` at `j=10`, leaving **204**. The separately optional exterior-ordinary-emitter scope stays **77** eligible levels; these two newly closed levels were already internal-only. `q^12` remains open; no whole key/shard follows.
