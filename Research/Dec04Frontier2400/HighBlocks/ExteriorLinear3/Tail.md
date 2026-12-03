# High Euler tail: order windows and an exact obstruction to scalar closure

Use precisely the [small-emitter origin hypotheses and `h≤38` theorem](Proof.md). For any lower endpoint `Q`, `r^hQ≤W` gives `r≤min(10^8,floor((W/Q)^(1/h)))`. Let `d=ord_q(r)`. Since `d|h+1`, `q>r` and `q>d`, the nonramified primitive factor rule gives `q|Φ_d(r)`. For real `r>1`, every pair of complex conjugate roots contributes `r²−2r cos θ+1` with strictly positive derivative, and the possible real factor `r−1` is also increasing. Hence `Φ_d(r)` is strictly increasing for `r>1` and integer bisection locates the first base `r≥3` where `Φ_d(r)≥Q`. No estimates from floating roots are used.

| `Q` | Remaining `(h,d)` windows | Raw integer base positions |
|---:|---:|---:|
| `10^20` | 14 | 100,131,947 |
| `10^24` | 10 | 9,627,978 |
| `10^26` | 5 | 187,169 |

The first line includes `[100000,100000000]` at `h=4,d=5` and 221,670 more raw positions at `h=6,d=7`. These are not prime counts; a full factor proof at `Q=10^20` is not obtained here. At `Q=10^26` the entire output is `q`: it has odd cofactor and any nonunit cofactor is at least 3, which would violate `σ(r^h)<3r^h/2` and `q·r^h≤W` when `q²>W/2`. In particular `h+1` is prime, by factorization of the geometric sum for composite length. The five surviving geometric windows have `h=4,6,10,12,18`; the last is the single nonprime base 28.

**A certified obstruction.** The relaxed size, purity, congruence, bans and order constraints at `Q=10^26` are not empty: `r=3162499,h=4` yields the prime `q=100028032089237271243675001=Φ5(r)`. The [geometry replay](Tail.py) proves primality of both bases (explicit Pocklington for `q`) and checks the exact scope. This is not an OPN witness: `(q+1)/2` forces the distinct large exterior ordinary prime `21705038203`, and charging that one row by the same disjoint exact net minimum already excludes this particular triple. The remaining finite classes need their own complete satellite/price evidence or another uniform argument; the sample does not settle them. No unverified `isprime` or factorization discovery counts are claimed.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Tail.py
```
