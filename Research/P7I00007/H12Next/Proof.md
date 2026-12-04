# Complete exclusion of h=12 for (7,18)

**Scope.** For an odd perfect number `N≤10^2400`, if `19∤N` and `v7(N)=18`, then `v_P(N)≠12` for `P=4534166740403`. This is one full first valuation, not the whole key. The final complement is empty on **each** of the three disjoint supports. No new factorization of the first `D` was required.

**Input.** [Low/Proof.md](../Low/Proof.md) and [Low/Prefix.json](../Low/Prefix.json) cover all exponents of the three largest forced prime roots at h=12 with **52,65,25** surviving triples, respectively on `3|N,5|N,3,5∤N`. The split is exhaustive since `7^18·3²·5` is already abundant; `3` cannot be Euler. The parent verifier directly checks all finite ranges, including the one-Euler cases. The supplemental [independent verifier](Check.py) requires the exact 142 triples as a set, not only these counts.

| Stage | Input | Result |
|---|---|---|
| Exact 5-component prefix forest | 52 / 65 / 25 support triples | 41 / 60 / 24 directly excluded; **11 / 5 / 1** remain |
| Fourth-root exponent | 17 remaining triples | 17 domains fully enumerated; only 31 children survive the restricted bound. Rebuilt child forests exclude 14; the 17 unclosed children project onto 11 original triples |
| Further exact roots | 17 remaining children | 37 split nodes, including 20 new nodes generated within this stage. Across these nodes only 66 exponents survive their restricted bounds: 46 close directly and 20 recurse; two nodes admit no exponent. **Zero remaining.** |

At most five exponents beyond the initial three need fixing on any path. The three certificates [base](State.json), [fourth axis](Split.json), and [later axes](Deep.json) give the whole tree, primes, choices, and forest edge indexes. Each selected axis lists every surviving exponent explicitly; all other exponents are excluded by an exact local test or its certified integer tail cutoff. Closed bounds are checked strictly against the integer `10**2400`, including the two base states whose decimal floor is exactly 2400.

## Why the bounds and splits are sufficient

For each exact prefix `z^e||N`, form `X=∏z^e` and `S=∏odd(σ(z^e))`. The odd factor `S|N`; excess valuation in an exact base is impossible. Otherwise `D=S/gcd(X,S)` is coprime to `X` and `XD|N`. A root must be a certified prime in `D`, or a known present support prime. The checker verifies that parents/children form disjoint rooted trees on certified primes, none banned or already fixed. It never trusts the bank as a claim of primality or divisibility.

For a vertex `z` taken to exponent `e`, its exact prime power contributes `z^e`; the odd σ with **all** primes of the pool (fixed support, D, compulsory support, all possible children) stripped contributes an independent factor. Across activated rows these external odd σ factors multiply, even if not mutually coprime: their product divides `odd(σ(N))=N`. They share no bases with the vertex or prefix charges. Child `q` enters the calculation only if `q|σ(z^e)`, using the actual σ valuation as a lower bound. Every child has only one owner. The pool's root D factors are removed from the base before their full vertex valuations are charged. These are the frozen Compose accounting rules with an exact exponent constraint on one root.

The checker evaluates each subtree as `(ordinary throughout, at most one Euler anywhere)`. It combines two pairs by `(a,b)⊗(u,v)=(au,min(av,bu))`, including the case where Euler is elsewhere or already fixed. Each ordinary exponent is even; an Euler exponent and its base are both 1 mod 4; banned divisors of σ are forbidden. Potential node exponents need only their first 32 admissible values because the remaining tail costs at least its next bare prime power. Truncating or capping a lower bound never makes it larger.

At a selected forced root `q`, keep all other trees and call their at-most-one-Euler minimum `L`. For every integer `j≥max(1,v_q(D))` satisfying `L*q**j≤B`, check parity, bans, oversupply into fixed rows, and the exact `j` forest cost. Beyond this finite range `L*q**j>B` excludes the full tail. Equality of the resulting integer list with the recorded children proves coverage. Each retained exponent becomes a new exact component, and a newly rebuilt forest is checked at the resulting prefix. This allows additional factors of σ to be rooted and fixes Euler when the exponent is odd. The chosen root, even if small, is not required to remain a root in the subsequent tree. In particular there is no attempt to add non-disjoint forest bounds or rely on a conjecture about unfactored co-factors.

## Cold replay

From the repository root, without `-O`:

```text
python -I -S -B Research/P7I00007/Low/Check.py
python -I -S -B Research/P7I00007/H12Next/Check.py
```

The second command imports only the common [ECPP primitive](../../NightSevenForest/Release/PrimeCheck.py) and Python's standard library; it recomputes all lower bounds, exact domains and tail cutoffs independently of Compose and all discovery code. It accepts only when the queue of unresolved exact prefixes is empty. The proof files supply 16+5 supplementary ECPP chains beyond the frozen bank of already verified chains. No network, WSL factor bank or discovery tool is needed for cold replay. Optional discovery used [initial donor forests](Build.py), [bank-assisted growth](Grow.py), [first split](Split.py), and [recursive exact splits](Deep.py). No frozen or ledger files modified.
