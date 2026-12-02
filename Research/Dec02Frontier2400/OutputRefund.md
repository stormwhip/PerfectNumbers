# Exact emitter-output multiplication and fixed-row refund

Scope: the canonical `(31,268)` branch with `3229^102 || N`, `N <= B = 10^2400`, Euler `q >= Q = 10^583`, and frozen constants `X = 31^268*3229^102`, `A = Phi_269(31)/3229`, `C = Phi_103(3229)`, `L = X*A*C`, `K = 10^56`, `R = 10^11+1`. See frozen `Research/DualKeyBreakthrough2400/Headroom.py` lines 9–50 and `Research/GeminiMorning2400/Key31x268/Verify31x268.py` lines 432–488. This note excludes two source windows, not the entire cutoff. The `c=22` result in particular must be projected by **source provenance**: the synthetic `(c,a)=(2,1)` bin has two other source windows.

## Product lemma

Let the actual internal ordinary emitter be `r^h || N`, with `r|A` and `c=v_r(A)`. Let `d` be its exact order modulo `q`, and `F=Phi_d(r)=q*t`. Since `q^5 > B`, the actual Euler exponent is 1. Thus `T=(q+1)/2` is odd. Write

```
i=v_31(T); j=v_3229(T); M=31^i*3229^j;
e=min(h-c,v_r(T)).
```

The odd parts of the four **distinct** sigma rows for `31^268`, `3229^102`, `r^h`, and `q`, multiply and divide `N`, not merely their least common multiple. Keeping the `A*C` factors, the cyclotomic factor `F` and the full `T` gives `A*C*F*T|N`; the extra `3229` from the first row may be dropped (or used to tighten the fixed support constraint `j<=101`). This argument remains valid if `A*C`, `F`, `T` have primes in common.

For `d in {19,23,29,37,43,53}` prime, neither 31 nor 3229 divides `F`: for a prime `p|F`, either `p=d` and `r=1 mod d` (and then exactly one `d` divides `F`, by LTE), or `ord_p(r)=d`, implying `d|(p-1)`. Neither alternative is possible for either fixed row prime. Also `gcd(F,r)=1` by the constant term. Use the exact rows `X*r^h` by taking the lcm with the product of the four output rows, without counting a single fixed-row valuation twice. Since `v_r(A*C)=c`, the result is:

```
N >= L*r^(h-c)*F*T/(M*r^e)
  > L*r^(h-c)*q^2*t/(2*M*r^e).
```

`K` and the odd kernel corrections are **not** multiplied into this output bound. They are used separately to bound `r,t`, and thus to make this inequality decisive. This distinction matters because the small ordinary factors charged in `K` may also be paid by the new output rows.

### Exact refinements

- If `b=7,11,19` divides `F` or `T` the canonical root condition fails. For `d=19`, this eliminates the exceptional `p=d` in the factorization of `F`; for all other listed `d`, no canonical banned prime divides `F` (by the order statement). Restrictions on `T` must be checked separately.
- Every nonexceptional prime of `t` is `1 mod 2d` because `F` is odd. Thus `t <= t_max < 2d+1` and exclusion of the sole possible exceptional factor `d` imply `t=1` (the exception is blocked when `d=19`, or cannot fit when `d=37,t_max=26`).
- If `k<=h-c` and `r^k | T`, then `r^k | F+t` since `F+t=t(q+1)`. With the positive representative of `-(1+r+...+r^(k-1)) mod r^k`, this provides a necessary **lower** bound for positive `t`. E.g. if `t_max<r-1` then `v_r(T)=0`, and if `t_max<r^2-r-1` then `v_r(T)<=1`. It is *not* safe to discard the `r^e` refund without such a check.
- For `(p,e)=(31,*)` or `(3229,*)`, the necessary local condition for `v_p(T)>=e` is `Phi_d(r)+t=0 mod p^e`. If `p|t` then the premise is impossible since `p` does not divide `F`. For `t=1` the local polynomial is univariate; its roots can be computed exactly by exhaustive residues mod `p`, direct simple-root check and Hensel lifting, or by enumerating all `p` lifts per root. Given root residues in `[0,p^e)` and an interval for `r`, use exact closed-interval intersection with arithmetic progressions, not merely numerical width.

## Two exact source windows

For each source use `r_lo=max(R,floor_root(Q-1,d-1))` from `q<=Phi_d(r)<=(r+1)^(d-1)`; in the nonsquare branch use `T0=floor(B/(L*Q*K*R))`, then `r_hi=min(floor_root(A/R,c),floor_root(T0/R,h-c))`. These are intentionally outward, and only necessary. Direct integer arithmetic gives:

| c | h | d | r_lo | r_hi | floor((r_hi+1)^(d-1)/Q) |
|---:|---:|---:|---:|---:|---:|
| 11 | 18 | 19 | 244843674682222700627601559053806 | 293662941102382486852679941248988 | 26 |
| 22 | 36 | 37 | 15647481416580199 | 17136596543724266 | 26 |

For both cases `t=1`, and `v_r(T)=0`. Exhaustive search modulo 31 and 3229 and simple-root Hensel lifting give the following full sets for `Phi_d(r)+1=0`:

| d | modulus | root residues |
|---:|---|---|
| 19 | `31^30` | `241228915027465767152095493539216604464083789`, `516907302981303665901936309375291309914150614` |
| 19 | `3229^14` | `9344115134599597801832296591358504116684965214753`, `12337111759385040378063409988393435994473374675370` |
| 37 | `31^30` | `434187723445727656034899571631076739377861879` |
| 37 | `3229^14` | `6292595940118774261619587887105840488083985178498`, `4334272400883827477735842956913902376539947525258` |

Since all residues exceed the respective `r_hi`, itself below the corresponding modulus, `M <= 31^29*3229^13 < 10^90`. Even the weaker lcm bound `N >= X*q*r^h*T/M` suffices here, since `h=d-1`, `r^h>=Q/2` (use `r>=R` and `(1+1/r)^h<2`), and `X>10^756`; this proves `N>10^2414` for both sources, contradicting `B`. The product bound is stronger still.

## Remaining 583 rows

The finite source inventory for the pending bins, as deduced by adding provenance to the frozen census (without rerunning CRT):

| output bin or source | true `(h,d,c)` | emitter cofactor shape | raw upper on `y=A/r^c` | upper on `t` | odd-kernel upper in nonsquare branch |
|---|---|---|---:|---:|---:|
| `(14,1)` | `(22,23,14)` | nonsquare | `1.550e25` | `1.990e22` | `1.884e26` |
| `(17,2)` | `(28,29,17)` | square | `1.682e42` | `3.297e23` | 1 |
| `(23,1)` | `(36,37,23)` | nonsquare | `5.223e23` | `8.059e19` | `5.587e27` |
| synthetic `(2,1)` after removing `(36,37,22)` | `(42,43,26)` | `u*v^2`, `u,v` prime | `1.930e35` | `3.952e13` | `1.513e16` |
| same synthetic bin | `(52,53,32)` | `u*v^2`, `u,v` prime | `2.636e37` | `8.220e7` | `1.108e14` |

For a nonsquare `y`, the separate size bound `ker(y) <= floor(T0/r_lo^(h-c))` is valid even when `y` is not squarefree. This gives a substantially smaller synthetic cofactor for `(42,43,26)` and `(52,53,32)`; moreover the latter has `r_hi=231071934608` and is directly excluded by any independent A-roughness certificate to `3.6e11`. It does not automatically improve raw `y` for the `(14,1)` or `(23,1)` sources (they are already squarefree since their `U_raw<R^3`). On these remaining rows the factor `t` is not forced into a singleton by order alone and the refund `M` cannot be bounded by lifting the roots of `Phi_d+1`; applying the above t=1 closure to them would be unsound.

The product lemma instead gives a forced return frontier, `M > L*Q^2*r_lo^(h-c-e_max)/(2*B)`. The table uses `i<=268`, `j<=101`; the listed minima are individually necessary, with the joint multiplicative frontier stronger.

| c | e_max from t_max versus r_lo | minimum i | minimum j |
|---:|---:|---:|---:|
| 14 | 0 | 91 | 26 |
| 17 | 1 | 88 | 25 |
| 23 | 1 | 79 | 21 |
| 26 | 0 | 98 | 29 |
| 32 | 0 | 99 | 30 |

For c=32, an alternative to extending roughness is to filter its at most 82,196,707 positive `t` via `t=1 or 53 mod 106`, then exhaust `Phi_53(r)+t=0 mod 3229^j` on the tiny exact emitter window. This is a proposed bounded certificate, not an observed exclusion; Hensel must explicitly handle any multiple roots in the initial residue scan.
