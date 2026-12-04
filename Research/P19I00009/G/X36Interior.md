# Original h6 anchor 2, x36 — interior Euler projection

**Partial only.** The exact rows are `19^30, T^2, S^6, A^2, 719850697^36`, with `T=σ(19^30)`, `S=SECOND[2]`, and `A=43534329360652033`. Scope is `[2,6,2,719850697,36]`. The code binds the original h6 overlay coordinate and authenticates the fixed subjects and the 13 priced owners. The existing h6 local abundance theorem is used for the pricing relaxation. This packet does not remove the original triple and does not address an exterior, named, or nonlinear Euler role.

For an unnamed interior linear Euler prime `q`, its exponent is 1, hence it occurs exactly once in the unpaid demand `D` and divides exactly one of its coprime unnamed blocks. These are peeled prime-index cyclotomic blocks at indices 7 and 37. The exceptional factor `d` is absent from each `Φ_d` block, so the cyclotomic source has multiplicative order `d` modulo `q`. Thus `q≡1 mod 2d`; Euler additionally requires `q≡1 mod 4`. For a target-return product `M`, `M|(q+1)` and `q≥max(5,2M−1)`. The existing paired price `raw` imposes `q≤floor(B M²/raw)`. Both endpoints are inclusive.

Set `m=lcm(M,4,2d)`. The divisor `q` and its reciprocal `c=Z/q` satisfy the CRT systems `(q mod M,q mod lcm(4,2d))=(-1,1)` and `(c mod M,c mod lcm(4,2d))=(-Z,Z)`. Four alternating endpoint passes intersect both residue classes with the positive product bounds. Every genuine divisor pair stays inside the resulting rectangle. For `q=lo+mx,c=cl+my`, the necessary product equation modulo `m²` is `lo*y+cl*x≡(Z−lo*cl)/m (mod m)`. Since `lo` is a unit, the number of pairs with `0≤x<n,0≤y<k` is computed by two signed Euclidean floor sums. Zero excludes the entire rectangle, even for `k>m`; a nonzero count is only a relaxation. Bounded exact divisor checks follow, with `v_q(Z)=1` required; other windows remain open.

The endpoint passes leave 113 rectangles for `Φ7` and 35 for `Φ37`. The square test removes 67 and 35 respectively; direct divisor checks remove 3 more for `Φ7`. The 43 surviving rectangles are all in `Φ7`; the `Φ37` unnamed interior linear role is exhausted.

See the [replay script](X36Interior.py) and [receipt](X36InteriorReceipt.json). The receipt digest is SHA-256 of compact JSON for the ordered residual tuples `[d,target_exponents,lo,hi,cl,ch,m]`; `--windows` regenerates those tuples for follow-up.

```text
python -I -S -B -X int_max_str_digits=0 Research/P19I00009/G/X36Interior.py --check
```
