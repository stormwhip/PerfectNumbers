# A stronger analytic purity threshold and the unique nonpure family

Use exactly the [small exterior zero-return emitter origin hypotheses](Proof.md). In particular `r≤10^8`, `h≤38`, `q>10^8`, `q·r^h≤W=12573336849685673179724354311367478522820441284883378`, and the true emitter flow to 31 and 3229 is zero. The canonical banned primes are 7, 11 and 19. This note adds a classification and threshold for `σ(r^h)/q`, **not** a new unconditional upper bound on `q`.

## Two competing monotone bounds

Let `d=ord_q(r)`. It divides `h+1`, is greater than 1, and is odd. Since `q>d`, the nonramified primitive factor rule gives `q|Φ_d(r)`. The [previous geometry](Tail.md) shows that `Φ_d(r)` increases for `r>1`. If `q≤Φ_d(r)/c` is a valid bound for some `c≥1`, the joint size condition also gives `q≤W/r^h`. These two bounds combine without purchasing any prime input twice. Bisect on integer `r` for the last `u` with `Φ_d(u)u^h≤cW`. Then for every integer base in the range, a uniform cap is

```
max(floor(Φ_d(u)/c), floor(W/(u+1)^h)),
```

where a nonexistent side contributes zero. The [cold checker](Cofactor.py) uses exact geometric values and both sides of the crossing, not interpolated logarithms.

For composite lengths `h+1`, enumerate **all** nontrivial divisors `d`, including `d=h+1`. With `c=1`, the largest cap is `332526110902432119900001` (length 25 and order 25), so `q≥10^24` forces prime length. At length 3 even the whole output is at most `Φ₃(10^8)<10^24`.

## Cofactor arithmetic at prime length

Now let `ℓ=h+1≥5` be prime and let `v=σ(r^h)/q`. Every prime divisor of `Φℓ(r)` either is `ℓ` (only if `r≡1 mod ℓ`, with valuation exactly 1 by LTE) or has exact order `ℓ` and is `1 mod 2ℓ`. The primes 7, 11, 19, 31 and 3229 cannot divide this output in the stated scope. In the nonpure case choose `c` to be the least prime allowed in the cofactor. Exact caps:

| `h` | Minimum allowed cofactor prime | Upper bound on `q` in the nonpure case |
|---:|---:|---:|
| 4 | 5 | `50146455740326778648860674` |
| 6 | 29 | `20821473525203024042705866` |
| 10 | 23 | `23401380572302385279409020` |
| 12 | 13 | `30877577486158744665942834` |
| 16 | 17 | `24166942203000283219715258` |
| 18 | 191 | `6690437638427996756759327` |
| 22 | 23 | `14352927991714553911873904` |
| 28 | 29 | `20302278867440710495351740` |
| 30 | 311 | `4549159538026202204498389` |
| 36 | 37 | `1219005140405475456876673` |

Therefore **purity holds for `q>50146455740326778648860674`**, compared with the former generic threshold `79288513826675024832856813`. Moreover **if `q≥4·10^25`, the only possible nonpure form is `h=4`, `r≡1 mod5`, and `σ(r^4)=5q`**. Indeed at `h=4`, the first nonramified allowed prime is 41, whose cap already fails at this endpoint; the factor 5 has valuation exactly one, so nothing else can occur if 41 and larger are impossible. That one factor is a new forced ordinary owner because `r≡1 mod5` precludes `r=5`. It cannot simply be added to the existing premium: it already belongs to the small paid group, and at exponent 2 its individual net price is `5^40/31^39<1`. Any further join must reprice the remaining small group separately or exploit forced `q+1` ownership.

## Certified obstruction to size-only purity below the threshold

`r=3978031`, `h=4`, and `q=50084432536731392398906861` satisfy `σ(r^4)=5q`, the joint size constraint, emitter zero-return, Euler-origin, exteriority, and bans. The checker proves primality of `r` and `q` without probable-prime assumptions. This arithmetic triple is **not** an OPN witness: `(q+1)/2` forces a distinct exterior ordinary prime `10183902508485439690709`, validated by Pocklington, and its exact disjoint net charge already excludes the triple. It proves only that the size/residue/cofactor relaxation cannot force purity throughout `q≥4·10^25`.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/ExteriorLinear3/Cofactor.py
```
