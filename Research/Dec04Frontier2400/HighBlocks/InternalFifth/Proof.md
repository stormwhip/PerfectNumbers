# No internal fifth-power Euler at the q+1 origin of (31,268):f102

**Claim.** In the canonical `(31,268)` first fiber `v₃₂₂₉(N)=102` under `N≤10^2400`, `7,11,19∤N`, if `q^5∥N` is Euler and `gcd(q+1,31·3229)=1`, then `q∤AC`. The result includes either sign of each positive crossed return, and zero true return; it does not address an exterior Euler base or count any whole Euler coordinate cell. Together with the independent [axis and double-positive fifth-power exclusions](../../../Dec02Frontier2400/AxisNineProof.md#L9-L13), every surviving fifth-power Euler base in this fiber must be exterior. The underlying scope and two compulsory blocks are as in the [parent proof](../BaselineAndLTE.md).

## 1. Price the actual internal multiplicity, then bound both target returns

Write `P=31`, `S=3229`, `X=P^268 S^102`, `Y=P^268 S^101`, `A=Φ269(P)/S`, `C=Φ103(S)`, `D=AC`. The two blocks are coprime, non-prime-power and have all prime factors at least `R=10^11+1`. If `q|Z∈{A,C}` let `c=v_q(Z)`; then `1≤c≤5`, `q≥R`, `q^c|Z` and `Z/q^c≥R`. These bounds use the actual multiplicity before testing the relaxed divisibility condition. Let `(i,j)` be the actual `P,S` valuations of `σ(q^5)` and `M=P^i S^j`; capacity implies `(i,j)∈[0,268]×[0,101]`.

Use the [published ordinary 1/8 reserve](../../../Dec02Frontier2400/Reserve8Proof.md), the [ordinary net premium for `q>10^8`](../../../Conserved2400/D/Proof.md#L13-L23), and the [two exterior rebates](../../../DualKeyBreakthrough2400/B/Rebate.py#L15-L29). The checker independently reconstructs the rounded loss ceiling `2^237` at scale 20, using full coordinate capacity, so the same ceiling is conservative for every actual return. All four rebate owners are exterior to `D`, and both refund children exceed `10^8`; none is the present internal Euler base or a small premium owner. There is no additional naked `D` charge. The reserve on ordinary supports is `(D/q^c)^(1/8)` and the Euler input is `q^5`, so the necessary inequality at scale 40 is

\[
 F q^{200-5c}\le G M^{78},\qquad F=X^{40}D^5Y^{78}10^{1680},\quad G=B^{40}2^{474}.
\]

At either odd target, order 1 would only contribute a valuation of the length 6, hence contributes zero. Order 2 is excluded by the origin condition. A positive coordinate thus forces exact order 3 or 6 and has no shift, since neither target divides 6. At that order, the positive target prime power divides `q^(p−1)−1`. [Nielsen Lemma 3.3](../../../LiteratureBreakthrough2400/LeakagePricing.md#L13-L13) applies: both targets are nonexceptional primes below `10^4`, `q` is a different prime, and `q≤max(A,C)<10^1000`. Thus `P^i≤P²q`, `S^j≤S²q`, with the same inequalities also true if a coordinate is zero. The combined estimate `M≤(PS)²q²` gives the finite upper cap

\[
 Q_c=\min\!\left(\left\lfloor(G (PS)^{156}/F)^{1/(44-5c)}\right\rfloor,\left\lfloor(Z/R)^{1/c}\right\rfloor\right).
\]

This does not assume the same output has support-disjoint factors for the two targets beyond the obvious distinct prime powers. The complete census uses the individual lower bounds `q≥max(R,ceil(P^i/P²),ceil(S^j/S²))` and the sharper per-pair `q≤floor((G M^78/F)^(1/(200−5c)))`.

## 2. Exact residue and divisibility checks

Every prime factor of block `Z` is `1 mod 2ℓ` (`ℓ=269` or `103`) by prime cyclotomic order. The Euler base is `1 mod 4`. The ban 7 and length 6 force `q=1 mod 7`: among all nonzero residues mod 7, only 1 makes its length-six geometric sum nonzero. Hence `q≡1 mod 28ℓ`. For a positive target coordinate, enumerate all Hensel roots of exact order 3 and 6 at the prescribed depth. Roots are simple because the target does not divide 6. A zero coordinate gets modulus 1 and **no restriction**, safely enlarging the tested set. In `A`, quadratic reciprocity gives `(q/P)=1` since the order of `P` modulo `q` is odd and `q≡1 mod4`; order 6 modulo 31 is nonsquare, checked on the exact four roots. Thus `A` needs only order 3 at a positive 31 coordinate.

For each class `q≡r mod H` with `H=28ℓM`, take the exact affine interval from the previous section. If `Z=q^c k`, the reciprocating divisor lies in the unique unit residue `k≡Zr^(−c) mod H`, with `max(R,ceil(Z/q_max^c))≤k≤floor(Z/q_min^c)`. The checker enumerates whichever of the direct or reciprocal intervals has fewer representatives; on the reciprocal side it verifies the exact root `Z/k=q^c`, original class, and unchanged endpoints. Every hit would fail the checker, even if composite, with no unverified primality test. Each class is covered by direct arithmetic, not a lattice heuristic or a probable-prime assumption.

```sh
python -I -S -B Research/Dec04Frontier2400/HighBlocks/InternalFifth/Verify.py
```

The [integer replay](Verify.py) reconstructs the [receipt](Receipt.json): 3,907 block/multiplicity/valuation bands pass the relaxed endpoint test before CRT, leaving 457 affordable residue classes. The shorter-side enumeration uses 7,477 exact divisions (1,237 in `A`, 6,240 in `C`), maximum 188 in one class, and has zero hits. This proof reuses the historical reserve and premium as dependencies, not their expensive full verification routines. Old small-return cases overlap; the statement is the full interior origin exclusion, not an addition of counts from earlier scalar subcases.
