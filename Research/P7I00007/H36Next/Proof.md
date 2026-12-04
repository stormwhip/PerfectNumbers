# One forest bound for all eleven h=36 Euler windows

Assume the `(7,18)` fiber: N odd perfect, N≤B=10^2400, 7^18||N, 19∤N, P^36||N. The previously replayed `../Windows.py` gives the Euler prime q, exponent 1, i=v_P(q+1) in 25..35. We use **only** V=P^25, q≥Q=2V−1 and q≡−1 mod V, q≡1 mod 4. It suffices to prove a single contradiction for each support case. All computed ratios below use the weakest common Q, without geometric carryover of an i-dependent optimum.

Set X=7^18 P^36, D=419 σ(P^36); the exact fixed sigma product is P D. It is odd, divides σ(N)=2N and thus divides N. We certify the primes 149,419,5041103 in D, each with valuation one; write A=D/(149·419·5041103). Since P≡3 mod 4 and q≡1 mod 4, reciprocity and q≡−1 mod P give `(P/q)=-1`. Thus q cannot divide σ(P^36), because P^37≡1 mod q would imply that P is a quadratic residue. Also 419<q. Hence X,A,q are disjoint and their product divides N. Nothing here requires A prime or squarefree.

Only one of 3,5 can occur: if both occurred, both would be ordinary below Q, and I(7^18) I(3²) I(5²)>2. Use three exhaustive cases, adjoining the present small prime, if any, as another forced root. For each case form a forest of uniquely owned certified primes below Q, disjoint from X,A,q; banned anchors/children are omitted. Every active root or child has an even exact exponent e≥2. For candidate exponent e of z, let s=σ(z^e). If s has a forbidden prime factor or if the fixed sigma output P D times s exceeds exact valuations at 7 or P, this e is impossible. Otherwise activate all owned children c|s with ordinary floor the smallest even integer ≥v_c(s), always at least 2.

For z, strip s of **all** factors shared with 2 X A times the product of **all** named nodes, leaving r. If r<Q or no integer k=r/q is possible, charge r; otherwise charge 1. The latter test uses k≡−r mod V and k≤floor(r/Q); when a unique positive residue candidate survives, require actual divisibility and r/k≡1 mod 4. A nonsurviving k proves q∤r. When q is not excluded, dropping the output entirely is conservative.

For any selected active inputs their sigma values multiply to a divisor of 2N by multiplicativity on distinct exact prime powers. Therefore their *odd* charged outputs multiply to a divisor of N even if several contain a common prime (valuations **sum**). These outputs are jointly coprime to all named input powers and X,A,q. This gives the product lower bound independently of how omitted sigma factors overlap. Child expansions charge only their own named inputs and stripped outputs, never the named child factor twice. The lower price at each node is a minimum over all even exponents starting at its prescribed floor; the exact suffix minima of `Verify.py` enumerate powers strictly below cap=10^780, and larger exponents pay at least cap by input alone. Cap is an imposed conservative cutoff for a size bound, not a claimed divisor. No Euler supplier or extra P-supply price is required.

## Cold replay

```
python -I -S -B Research/P7I00007/Windows.py
python -I -S -B Research/P7I00007/H36Next/Verify.py
```

The latter uses the local trees, shared HighNext primality rows and the deterministic `BigPrime.py` certificate kernel; there is no dependency on WSL, factor tables, PARI, SymPy, GMP-ECM, probable primality, or other discovery routines. It recomputes geometric sums iteratively, takes full suffix minima independently of the discovery solver, checks every reachable node's primality and compares exact X A Q times the product of root prices with B. `Final.json` records the actual root prices and counts for independent rechecks. All cases are strictly above B: in `neither / 3-present / 5-present` order, the exact lower bounds divided by B are respectively greater than 2.658, 1.7125·10^10, and 4.296. Thus **h=36 is excluded**, not the whole shard.
