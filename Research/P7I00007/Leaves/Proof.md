# What survives the h=58 leaf/window intersection

**62 of the 667 open V22 leaf scopes remain anywhere in the seven windows.** This is the complement of the leaf/window and roadblock filters alone, not a proof that any of the 62 contains a solution. The separate [forest argument](../Forest/Proof.md) excludes the entire fiber. At `i = 51,...,57`, respectively, **62, 59, 53, 51, 48, 43, 40** leaf scopes survive (356 pairs out of 4,669).

## Inputs and scope

Fix an odd perfect `N <= 10^2400`, `7^18 || N`, `P^58 || N`, `P=4534166740403`, `19 ∤ N`. The upstream `window58` proof gives one Euler prime `q || N`, `v_P(q+1)=i` in `51..57`, `q` coprime to `D0=419 sigma(P^58)` and `q >= a_i=2P^i-1`. Do not substitute the minimum for the actual Euler prime in divisibility statements. The replay checks the prior history and window bound, then replays the pinned V22 tree (16,453 closed, 667 open). The leaf index is zero-based traversal order; the certificate line and complete state are preserved.

The `i=51` floor alone excludes 246 fixed-Euler leaves: each already has an exact odd-exponent row with prime less than `a_51`. For the other 421 leaves use `x=product(p^e)` over exact rows, `s=sigma(x)`, `d=s/gcd(s,2x)`. Perfectness gives `xd | N` because the exact rows are unitary and `s | 2N`. Each has `d/gcd(d,D0) < a_51`. Since `q` is exterior to `D0` this proves `q ∤ d`; the even parity of the exact rows proves `q ∤ x`. Exact comparison `xd a_51 > 10^2400` closes 269, leaving 152. These are not all as described in strategy §B.5: 138 have 3 present, but only 21 have present set exactly `{3,11}` and 117 have just three exact rows. Of the 14 branches banning 3, the final one has 61 present.

## Window-aware pruning

For each surviving leaf and each window separately, first repeat the exact size test. Let `T=1657512883366138664291` and `R=D0/(419T)`. Split `d = c u` with `c=gcd(d,R)`. The prior replay proves all prime divisors of `R` exceed `10^7` by order 59 and exact trial division of `118k+1`. Extract from `u` all primes below 3000 and the certified `T`. Take the union of these with present support. Each such `p` is below `a_i`, hence ordinary, outside exact support, and explicitly checked coprime to `c`. If `k=v_p(u)` then its exponent is at least `g=max(2,2 ceil(k/2))`. Increase `xd` by `p^(g-k)` to get `m` with `mq | N`. Any size comparison is made on the integer product, never on rounded logarithms.

For the abundancy upper bound start with `s/x`, multiply by `p/(p-1)` for each of the just-accounted ordinary primes, and by `(a_i+1)/a_i` for the Euler prime. For an unlabelled block `b` with all primes `>=t`, multiply by `(t/(t-1))^k` where `t^k <= b < t^(k+1)`; use `t=10^7` on `c` and `t=3000` on the rest of `u`. Counting a common prime twice here is conservative: these are upper bounds, not independent size charges. A lower-abundancy test instead uses only the actual known ordinary minima (and omits the Euler contribution).

Every still-unaccounted prime is ordinary, not in `d` or `x`, and costs its full square on top of `mq`. Iterate over the smallest unbanned, not-explicitly-counted odd primes. Greedily take their squares until the next cannot fit alongside `m a_i`. If this many initial primes have upper abundancy product still at most 2, no competing choice can reach 2 (their primes are termwise at least as large and every finite ordinary factor has strictly smaller abundancy than `p/(p-1)`). This allows primes of the unlabelled blocks to appear in the *candidate* list, but counts no such square as obligatory on top of `m`: the list bounds the actual **new** support by replacing it with smaller candidates. For 3-present open cases, split over **every** even exponent from the valuation minimum to the last fitting `x(d/3^k) a_i 3^e <= B`. Recompute arithmetic, conflicts, size and roadblock in each child, including a fresh Euler-exterior test; the unenumerated tail violates the parent's exact integer size bound. A split closes only if all children close. The per-window reasons and all open indices are in [Intersection.json](Intersection.json).

## Reproduction (repository root, standard-library Python)

```text
python -I -S -B -X int_max_str_digits=0 Research/P7I00007/Leaves/Export.py --check
python -I -S -B -X int_max_str_digits=0 Research/P7I00007/Leaves/Intersect.py
python -I -S -B -X int_max_str_digits=0 Research/P7I00007/Leaves/ReplayLeaves.py
python -I -S -B -X int_max_str_digits=0 Research/P7I00007/Leaves/TestLeaves.py
```

[ReplayLeaves.py](ReplayLeaves.py) independently obtains all states from V22, compares the full [export](OpenLeaves.json), independently strips valuations instead of using the producer's gcd formula, and checks every named closure and the exact summary. It shares the upstream proof engines for the prior window theorem and V22 partition, not the new classifier. An `open` is a non-claim; only exclusions require witnesses. [TestLeaves.py](TestLeaves.py) checks that three false promotions are rejected. The remaining distinct leaf union comprises 57 with 3 present, plus the five with 5, 11, 13, 17 or 23 present and 3 banned.
