# h=58: exact supplier windows and two additional polynomial exclusions

**Complete necessary-cell exclusions** `(i,u)=(51,6),(51,5),(52,5)`. Not an exclusion of `i=51` or `52` or `h=58` as a whole. No assumption on the unproved factorization of `A'`. `[l,h]` always includes both integer endpoints.

## Input and accounting

Use the [accepted LowKeys proof](../../Dec04Frontier2400/LowKeys/Proof.md): `P=4534166740403, X=7^18 P^58, B=10^2400, q=q_E` has exponent one and `q>=Q=2P^i-1`, for `51<=i<=57`. Set `t=1657512883366138664291`, `A=Phi_59(P)/t`. A forced ordinary supplier `r^g` of `q` has `d=v_r(A)>=2`, `r>10^7`, `r=1 mod 118`. `u=v_P(sigma(r^g))<=57-i` by total supply. We investigate `u>=1`; the zero-supply windows are not a CRT consequence. The old forced block was `419*t*A`. Both `419,t` occur once there, and both are ordinary, so `D=419^2*t^2*A` is forced and `gcd(D,r^g)=r^min(d,g)`. Since `q P^u|sigma(r^g)<3r^g/2` and `X D q r^max(0,g-d)|N`, put

```
M=floor(B/(XQ)), G=floor(B/(XDQ)), V=floor(2XD Q^2 P^u/(3B)), C=floor(2Q P^u/3).
```

Then `r^g<=M`, `r^g>C`, `r^min(d,g)>V`, and `r^(g-d)<=G` if `g>d`. These are necessary not sufficient bounds; the overlap inequality is strict. As `(10^7)^246 > M`, `g<246<P`. The case `r=1 mod P` would give `sigma(r^g)=g+1 mod P !=0`. Otherwise the odd order `o=ord_P(r)>1` divides both `g+1` and `P-1=2*13*19*15913*576791`; so `o=13,19` only. As `g+1<P` and `P` odd, LTE gives `v_P(sigma(r^g))=v_P(r^o-1)`. Thus `g>=12`, `g=o-1 mod 2o`, and `r^o=1 mod P^u`, `r!=1 mod P`. No assertion that this congruence gives *exactly* `u` is needed.

For each `d>=2`, `g` of the specified parity/order, the complete necessary interval tested is

```
l=max(10^7+1, floorRoot(V,min(d,g))+1, floorRoot(C,g)+1)
h=min(floorRoot(A,d), floorRoot(M,g), [floorRoot(G,g-d) if g>d]).
```

Exhaustive because `r^d<=A`, `r^g<=M`; tails stop when the respective lower base `10^7+1` is too large. For the small-`d` test, overlap with the *original*, weaker `D` and `r<=floorRoot(M,12)` alone rules out only `d<=5` at `(51,6)`; it does **not** suffice to discard every `d<=8`. Using the unpaid `G` bound as above, the *only* surviving `d<=8` interval there is `(o,g,d)=(13,12,8)` with endpoints

```
1345162105294051809439913306931650646992672961254750569373953
12504317787391424444644733975687122238453398991034287945842456
```

It has zero order-13 CRT representatives. For `d<=8` the simpler upper bound `r<=floorRoot(G,4)` also follows since `g>=12`.

## The 470, and the tighter 191

With `(i,u)=(51,6)`, let `U=floorRoot(A,9)`. If `d>=9` then `r<=U`; otherwise `floorRoot(G,4)<U`. Thus the single complete uniform interval `[10000001,U]` has upper endpoint

```
16083385846717067348189777688925637464880624872682797866814061879301052426058230
```

and CRT stride `118 P^6=1025337706757804654856569883018319821878172322174154816820242017273818744663622`. The `12` and `18` residue classes give respectively **191 and 279; zero of the 470 integers divides A**. After all interval constraints, the 86 and 58 nonempty `(g,d)` rows for orders 13 and 19 respectively merge into four disjoint intervals per order. Only the fourth order-13 interval (from the displayed small-`d` lower endpoint up through `U`) contains candidates: **191 and 0**, respectively. The 279 were a harmless uniform-bound overcount. Every raw interval, merged interval and exact integer count is in [Certificate.json](Certificate.json).

## Independent complementary and short-polynomial checks

For each interval and CRT class `r=z mod m`, `m=118P^u`, split at `floorRoot(A,d+1)`. Below the split enumerate possible `r` where tractable; above it enumerate `s=A/r^d` in `[ceil(A/h^d),floor(A/max(l,cut+1)^d)]`, `s=A z^(-d) mod m`. Test exact division and that the quotient is the required integer `d`th power. Cost cap means **unknown** if too expensive, not a negative result. The checker also uses any independently empty full merged CRT cover. At `u=5` these checks leave only `(o,g,d)=(13,12,9)` in each of the two possible `i` windows.

[Witness5.json](Witness5.json) stores optional-discovery lattice output, including the `d=10` segments for independent redundancy. The 120 records cover all the relevant `d=9,10`, twelve exact-order-13 classes, and multiplicative subintervals (72 short polynomial, 48 direct short-range proofs). To check an integer polynomial `c(k)` for `r=z+mk`, put `v=z/m mod A`. Its Taylor coefficients at `-v` below degree `d` vanish mod `A`; since `r|(k+v)` and `r^d|A`, this gives `r^d|c(k)`. Check `sum |c_j| floor((h-z)/m)^j < l^d <= r^d`; thus `c(k)=0`. But the primitive part has *no* root modulo its small witness modulus. All checks are integer arithmetic. This closes both `u=5` cells **without** enumerating the trillions of CRT representatives. No LLL implementation is trusted in replay.

## Cold replay

```
python -I -S -B Research/P7I00007/CRT/Verify.py
```

The standalone [checker](Verify.py) reconstructs `A` by geometric division and roots by a primitive generator and digit-by-digit Hensel, independent of [the producer](Build.py)'s geometric sum/Teichmueller construction. It recomputes every inclusive interval, count, roots and divisibility tests for the complete exclusions, verifies every polynomial, and checks the per-cell residual exact `(o,g,d)` list against [Summary.json](Summary.json). `base_checks`/`cofactor_checks` there count per raw row and need not be distinct. `open_gd` means *not excluded here*, not feasible. On local Python 3.11, cold isolated run ~1.9 seconds. The only optional dependency is python-flint for [lattice discovery](Lattice.py); no third-party modules, scratch, network or producer invocation are needed for verification.
