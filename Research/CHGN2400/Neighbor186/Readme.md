# Exact `(19,46).q10.f16.h186` and `.h184` proofs

The bound is `N ≤ 10^2400` and the fixed components are `19^46`, `Q46^10`, `4098026841288271^16`, and `23^h` for `Q46=(19^47−1)/18`. No Euler location or exponent is assumed. **Both exact heights are proved.** The results reduce the named [h190 inventory](../Neighbor190/Readme.md) from 89 remaining heights to 87; no parent or lower height is claimed.

## Exterior improvement: price complete parity blocks

**Disjoint completion lemma.** Suppose `N=X·D·T`, `X` consists of exact components, `D=∏D_i` with pairwise coprime `D_i` coprime to `X`, and the Euler prime `q` lies outside `XD`. For each prime divisor `p` of a block, `v_p(N)` is even, so `v_p(T)≥v_p(D_i) mod 2`. Thus the squarefree kernel `κ(D_i)=∏_{v_p(D_i) odd}p` divides `T`. The `κ(D_i)` are pairwise coprime and coprime to `q`, so `q∏κ(D_i)` divides `T`. Any independent lower bound `c_i≤κ(D_i)` gives `q≤⌊H/∏c_i⌋` when `T≤H`. A verified complete factorization of a squarefree block lets us set `c_i=D_i`. This **replaces** the older price for that block; it may not be multiplied by another estimate on the same support. A return cost would need a separate disjointness check before multiplying it into this premium; this packet uses the minimum of independent exterior bounds instead. In these two seeds, `v23(U)=g` for `U=X/gcd(X,σ(X))`, so `23^j/gcd(23^j,U)=1` for every enumerated depth `0≤j≤g`: there is no extra 23-adic price to multiply. The lemma does not prune internal Euler candidates.

| Height | Fully priced coprime blocks | Previous raw exterior progression terms | After |
|---:|---|---:|---:|
| 186 | `11 × 3937230404603`, `103 × 62246266355102810647` | 5,987,081,099,796 | 0 |
| 184 | `292561`, `1925658337781 × 5713839242138307627889538424597962861` | 2,260,709,881,995,544 | 0 |

The [replay](Replay.py) checks exact products and deterministic 64-bit primality. The two larger primes have Pocklington base-2 certificates with divisors of `p−1` respectively `47527 × 8990239` and `456581 × 15536656901551`. Both selected products exceed `√p`; the verifier checks their factors, divisibility, Fermat identity and coprimality tests. It counts the old progressions arithmetically, not by enumeration.

## Order and nonlinear checks

At h186 the additional 73-bit residual `6411365434575589496641` is not assumed prime. Because it divides `Φ17(23)` and is coprime to 17 and 22, every prime factor has multiplicative order 17 for base 23. The verifier checks the same premises for every admitted block, including the inherited order-11 and order-17 residuals. The order list is `[11,17,17]`. Suppressing only the new restriction in diagnostic mode leaves the internal coverage and exact gap coordinates unchanged: the small block is already handled by direct progression work.

At h184 the old nonlinear per-window cap of 500 first rejects a 1,583-term direct window (order 2, Euler index 5, return depth 180, 1,899-bit block). Raising **only** that cap to 3,000 in the [exact nonlinear wrapper](Nonlinear184.py) processes all 12 internal windows (4,255 direct or complementary probes), 1,155 roots and zero nonlinear exterior terms. The changed cap does not bypass any checks. Exactly the same coverage is obtained with cap 10,000.

The fresh gap arithmetic uses authenticated h212/h210, h208, h204, h198, h196, h192 and h190 divisor witnesses, only intersecting intervals of identical progression block, modulus and residue. The h184 replay also authenticates all 28 h186 fresh witnesses and can borrow their intersecting pieces; this reduces its fresh gaps from 33 to 24, without assuming the h186 exclusion. Both heights' fresh gaps are entirely in the 1,899-bit `Φ11(Q46)/94254617349630233` residual, with all widths measured in progression indices. Discovery is not part of the trusted standard-library replay.

| Height | Nonlinear roots | Wide linear calls | Direct linear probes | Fresh gaps | Widest gap (bits) |
|---:|---:|---:|---:|---:|---:|
| 186 | 1,156 | 83 | 389,121 | 28 | 433 |
| 184 | 1,155 | 84 | 389,121 | 24 | 442 |

The [h186 archive](H186.json.gz) is 1,462,993 bytes, with 160 centered tiles and maximum attempted dimension 16 (largest scaled entry 16,561 bits). Its SHA-256 is `8d798e35d398d12481664e790b89fae2ffd699c3411484c4df9be8ec7db949a2`. The cold replay took about 6.4 seconds. The [h184 archive](H184.json.gz) is 11,338,181 bytes compressed and 24,079,717 bytes expanded, with 874 centered tiles and maximum attempted dimension 16 (largest scaled entry 16,701 bits). Its SHA-256 is `cffc84dfa412c367f53a53d6c3fcbff87f6914c9972749625455218fb66c3393`. The h184 cold replay took about 23.2 seconds.

```text
python -I -S -B Research/CHGN2400/Neighbor186/Replay.py 186
python -I -S -B Research/CHGN2400/Neighbor186/Replay.py 184
python -I -S -B Research/CHGN2400/Neighbor186/Test.py
```
