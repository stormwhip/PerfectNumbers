# Exact low-valuation branches of (7,18): partial exclusions

Scope: `19∤N`, `7^18 || N`, odd perfect `N≤B=10^2400`, `P=4534166740403`, `P^h || N`. No entire `h` is closed. The inputs are the **existing** complete factorizations, forests and ECPP chains from [Keys7low](../../FlashOvernight2400/Keys7low/718/Proof.md); no refactorization or probable-prime assumption. The three *disjoint* supports are `3|N`, `5|N`, and neither. They exhaust all possibilities: 3 cannot be Euler, so if both occurred then `7^18·3²·5 | N`, and `σ(7^18)·13·6 > 2·7^18·9·5` contradicts perfection by monotonicity of abundancy.

## Exactly what is excluded

For each h take `A>Y` the two largest prime factors of `D=419σ(P^h)`; `i=v_A(N), j=v_Y(N)`. All A here are `3 mod 4` and require i even. The single-axis domains below include **every** positive exponent `e` with `X z^e≤B`, `X=7^18 P^h`, compatible with Euler parity (`e` even, or `z=e=1 mod 4`). This domain is deliberately a rectangular overestimate: the denominator does not claim both powers together already fit. Endpoints are inclusive; outside the domains the single prime power alone with X is impossible. Entries are exact remaining tuple counts, **not** counts of possible numbers.

|h|A, Y|i domain; j domain|pairs per support before forest|remaining pairs: 3 / 5 / neither|
|---:|---|---|---:|---|
|12|85- and 35-digit roots below|2..26 even; 2..64 even|416|11 / 17 / 9|
|6|`47104141373523161143798381165060954748808467`, `111777812807723328113`|2..52 even; 1..114 Euler parity|2236|**50** / 37 / 31|
|2|`4721697244987`, `8263`|2..186 even; 2..602 even|27993|520 / 329 / 297|
|4|`877121779867765511`, `388940209901`|2..130 even; 1..201 Euler parity|9815|147 / 121 / 82|

`h=12`: A=`4547288990943010092092511037353049087678258499428742962230027555814624251134502467291`, Y=`21895278790704874300882567104376223`. Across all supports **i∈{2,4,6}**, with i=4 possible only on the `5|N` support. For example, on `3|N` the complete two-axis complement is `(2,{2,4,6,8,10,12,16,18})` or `(6,{2,4,10})`. Splitting `k=v_T(N)` for `T=58334228144221877639715717493129` (third largest), the domain at each retained pair is all `k≥1` with `XA^iY^jT^k≤B` and `k` even or `1 mod 4` (the overall largest k is 62). Of **434 / 646 / 356** such triples over those retained pairs, exactly **52 / 65 / 25** survive our tests. The k projections are respectively `{2,4,6,8,10,12,16,18}`, `{1,4,6,10,12,16,18}`, `{4,6,10,12,16}`. These projections must not be multiplied as if independent.

`h=6`: the first two-axis test leaves 51 / 37 / 31; refixing all four exact components also excludes `(i,j)=(18,1)` on `3|N`. `h=2,4`: only the two-axis test is asserted. The machine-readable [pair complements](Certificate.json) group first-axis values with identical exact lists on the second; each `[a,b,s]` is the inclusive range `a,a+s,...,b`. An empty second list means every second value was excluded. The [final refinements](Prefix.json) give all surviving pairs for h=6 and all h=12 triples as `[i,j,third-axis-ranges]`. Thus the complement for *each support* is recoverable without rounding or inference. Every row still has survivors; never sum these counts with those of other certificates.

## Arithmetic proof

1. Verify all D factors to 64-bit deterministic MR or by replay of the frozen ECPP chain. Start from the matching residual forest for h. Add the required support prime as a root, drop banned vertices and unreachable descendants, and prevent additional owners of any root. Subtrees are used only when the child prime divides the parent's actual outgoing σ. Absence of a child never means absence of its prime in N.
2. Use the frozen Compose forest accounting. Each root pays its exact power and the odd part of its σ stripped of all pool primes (exact components, D, present primes and potential children). External residual σ factors of distinct *active* sources multiply by `σ(N)=2N`, even when they overlap one another; they are outside all vertex bases. Include a unique child only if forced; charge its valuation at least the exponent in its parent's odd σ. For each subtree keep `(no Euler, at most one Euler)` and combine by `(a,b)⊗(u,v)=(au,min(av,bu))`. This includes Euler outside the forest. A truncated head of 128 admissible powers is safe: the remaining tail contributes at least the first unprocessed bare power. Caps at `B+1` only weaken an exclusion.
3. At the two selected roots replace minimization over exponents by the **exact** selected exponent; reject bad σ divisors or excess supply into fixed components, and forbid two Euler placements. Cross-axis tests enforce supply from A to Y and from Y to A. Record a pair only when it remains after all these necessary tests. For the h=6 and h=12 refinements, rebuild exact `X',S',D'` including the two selected powers, using the valuations of the product of all odd σ in the fixed prefix; promote any now-compelled donor vertices to roots and remove fixed vertices. Reject banned prime, exact oversupply, abundance or size conflicts. On h=12 repeat after selecting the third exponent. The size cutoff for a third exponent is based on the exact prefix, not a floating-point logarithm.
4. [Independent checker](Check.py) imports only the common ECPP primitive and Python stdlib; it imports neither producer nor Compose. It reconstructs donors by reachability, checks products and support, recomputes the odd σ directly, evaluates two-state integer costs with a separate recursion, enumerates the entire finite rectangle, and verifies *equality* to both complement files, not just agreement of counts. This verifies the stated exclusions; it is not an existence test for the residual tuples.

Offline replay (from repository root, without `-O`):

```text
python -I -S -B Research/P7I00007/Low/Check.py
```

All 12 support rows passed. Optional generation: run [Exact.py](Exact.py), then [Refine.py](Refine.py) in the same Python mode. No modifications to frozen data or ledger.
