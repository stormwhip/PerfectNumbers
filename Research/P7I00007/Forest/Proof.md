# Closure of the (7,18), h=58 fiber by a conditional ordinary forest

Assume an odd perfect number `N ≤ B = 10^2400` in this fiber. Use exactly the established [LowKeys window lemma](../../Dec04Frontier2400/LowKeys/Proof.md) and [its replay](../../Dec04Frontier2400/LowKeys/Replay.py): `P=4534166740403`, `X=7^18 P^58`, `D=419·σ(P^58)=419·sat·A`, `sat=1657512883366138664291`. The exterior Euler prime `q` has exponent 1, with `i=v_P(q+1)` in 51..57 and `q ≥ Q_i=2P^i−1` (a capped value of 57 suffices for the last window). If the ordinary atom `r^g` supplies `q`, then `r² | A`; in particular no squarefreeness assumption is needed. Indeed `σ(7^18)=419P`, `q∤D`, so a supplier other than the fixed atoms and q must exist. The prior overlap bound applies to each such supplier.

## What the certificate counts

The [packet](Grown.json) is a rooted, uniquely owned candidate forest, with roots 419 and sat; both divide `N`. The children listed for a node are **conditional**, not jointly compulsory. For actual exponent `k` on `z`, activate precisely those children `c` for which `c|σ(z^k)`. Since `σ(N)=2N` and `c` is odd, every activated child divides `N`. Historical owner pairs which never contribute at even exponents are harmless. All 483 labels are proved prime (deterministic MR64, replayed ECPP, or recursively checked Pocklington witnesses); every label is different from 7, P, 19, and 2, and is `<Q_51`, so has even exponent. All are coprime to `A` and have `z^247 != 1 mod P`. If `P|σ(z^k)`, either `z=1 mod P` or its order divides the odd `k+1` and `P−1=2·13·19·15913·576791`. As `3^15912>B`, the only possible odd orders other than 1 are 13, 19, 247. All are rejected by the power test.

The lower mass `L(z)` is the minimum of `z^k·product L(c)` over all even `k≥2` for which `19∤σ(z^k)`, with the product taken **only over activated children**. A cap of `B+1` is permitted. Ascending search stops when `z^k ≥ best`, which dominates this and every later exponent without any heuristic cutoff. Unique ownership and reachability certify disjoint subtree products. Induction bounds the product of actual prime powers of all reached nodes. Thus for the actual realized forest part `F` (full prime powers), `F ≥ M=L(419)L(sat)`. No `A` or unknown cofactor is priced in this mass. The [verifier](Replay.py) freezes the packet's normalized SHA-256 and the two exact minima.

| log₁₀ minimum | 419 | satellite | product |
|---|---:|---:|---:|
| Historical 419 edges only | 78.666421 | 42.438914 | 121.105335 |
| Enlarged forest | 110.139215 | 174.647788 | **284.787004** |

The [discovery code](Grow.py) is optional. It factors only minimizing branches and reuses historical donor edges where possible. Partial factorization or a failed primality search simply omits an edge. In particular `σ(sat²)=1303·5288318549202682771·398705110304867085721`; unique ownership need not allow *all* factors of an individual σ to be charged there. No generator or external package is used by the verifier.

## Short closure (no supplier price or CRT)

Write `N=X·q·F·Y` by removing entire prime-power components. By construction `X,q,F,Y` have pairwise coprime bases. Because `q` divides σ of a supplier with square dividing `A`, that entire component is in `Y`: it is neither fixed, Euler, nor in `F`. Thus `q|σ(Y)`. Moreover `v_P(σ(X))=1`, `v_P(σ(q))=i`, `P∤σ(F)`, and `P^58|σ(N)=2N`, so `P^(57−i)|σ(Y)` (trivial at `i=57`). Since `q≠P`, we have `qP^(57−i)|σ(Y)`. Multiplicativity for full disjoint components gives `σ(Y)/Y ≤ σ(N)/N=2`. Therefore

`N ≥ X M Q_i² P^(57−i)/2`.

The strict integer test `X M Q_i² P^(57−i)>2B` passes individually for all seven `i`. The worst log-threshold for `M` is 283.508623 at `i=51`. This argument never adds a second copy of `r`, `A`, or a supplier's mass.

## Separate sharp B.4 threshold replay

Take `u=min(v_P(σ(r^g)),57−i)` and `t=57−i−u`. Then `r^g > (2/3)qP^u`. All other P-supplying ordinary components comprise a set `S` disjoint from `X,q,r,F`. The verifier checks **unit loss** for demand at most six: if `z^k` supplies `v` P-units, use `w=min(v,t)`. For `w>0` the order `o∈{13,19,247}` divides `k+1`, and LTE gives `P^w|z^o−1` because `k+1<P`. For order 1, `P|k+1` would be impossible. A deficit `z^k<P^(12w)` implies `z<P^w` since `k≥o−1≥12`; the least residue is the only candidate. Generate all exact-order roots from primitive root 2, uniquely Hensel-lift all of them to each level `w=1..6`, and rule out each deficit using a fixed/banned label, parity, an explicit Fermat composite witness, or exact size. Thus the product of atoms in `S` is at least `P^(12t)` by summing capped valuations (and trivially at least 1 if `t=0`). This avoids applying the looser 57-unit loss in the strategy note. The [integer replay](Replay.py) tests `2 X M Q_i² P^(u+12t)>3B` (or the independent `X Q_i A M>B`) throughout the 28 windows. The maxima among sharp B.4 thresholds (log₁₀, for display only) are:

| i |51|52|53|54|55|56|57|
|---|---:|---:|---:|---:|---:|---:|---:|
| threshold |283.384|270.727|258.071|245.414|232.758|220.101|207.445|

## Reproduction

```sh
python -I -S -B Research/P7I00007/Forest/Replay.py
python -I -S -B Research/P7I00007/Forest/Negative.py
```

The [mutation tests](Negative.py) reject changed bytes, duplicate ownership, a cycle, a composite node, a forged Pocklington witness, and the loss of a critical conditional edge. This is an exclusion of **h=58 only** for the stated fiber and bound, not a general odd-perfect-number exclusion.
