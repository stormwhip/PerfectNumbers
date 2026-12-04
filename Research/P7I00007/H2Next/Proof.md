# Whole h=2 fiber closes

Assume an odd perfect `N ≤ 10^2400`, exact `7^18` and `P²`, and canonical `19∤N`. This **excludes the entire first valuation 2**, not every number divisible by `P²` and not the whole `(7,18)` shard. No residual exponent tuples, search coverage fractions or additive combinations of older partial results are used.

Run `python -I -S -B Research/P7I00007/H2Next/Whole.py`. The [cold checker](Whole.py) reads one [packet](Whole.json.gz), SHA-256 `adc940cba052fa68911fda1f38e839f8752f2b225863f4d41a6f63d2edb500d5`, and replays each lower bound with two different integer recurrences. No WSL, SymPy, factor bank, heuristic, cached search results, or network needed. The packet contains 825 large-prime ECPP chains. All others use range-checked deterministic MR64. The bank `/home/storm/opn/facts.idx, facts.dat` and PARI/GP supplied discovery hints and new certificates only.

**Compulsion.** Recompute `σ(7^18)=419 P`, `P=4534166740403`, `X=7^18 P²`, and `D=419 σ(P²)=31·199·229·373·419·8263·4721697244987`. Check all factors prime and `gcd(D,X)=1`. Thus `XD | N`. The seven primes in `D` are always present; no implied exact exponents are assumed.

**Exhaustive support split.** Write `I(m)=σ(m)/m`. For every divisor `m | N`, `I(m)≤2`. Since 3 cannot be Euler, `3|N` implies `3²|N`. Therefore `3,5` cannot both occur: `I(7^18)I(3²)I(5)>2`. Also, **if 3 occurs, 11 cannot occur**, as follows. Compute the exact rational

`J = I(X) ∏_{p|D} I(p^e_p)`, taking `e_p=1` for `p≡1 mod 4`, `e_p=2` otherwise. These are conservative, jointly valid minima whether or not a root is Euler. If both 3 and 11 occur then `11² | N` (11 cannot be Euler either). For `v₃(N)≥4`, `J I(3⁴) I(11²)>2`; if `v₃(N)=2`, `σ(3²)=13` forces 13 and `J I(3²) I(11²) I(13)>2`. The primes `3,11,13` are distinct from the seven mandatory roots and from `7,P`. Thus we may split the 3-present case on 13, with no assumption about the Euler placement. The four branches below exhaust every possibility:

| Support beyond fixed roots | Additional absent primes (all also exclude 19) | Roots | Edges | `log₁₀` of Compose lower bound |
|---|---|---:|---:|---:|
| 3 and 13 present | 5, 11 | 9 | 3059 | 2410.035542759855 |
| 3 present, 13 absent | 5, 11, 13 | 8 | 2815 | 2438.937342481246 |
| 5 present | 3 | 8 | 1716 | 2414.925631113008 |
| neither 3 nor 5 | 3, 5 | 7 | 1626 | 2435.827456696855 |

**Why the forest product is sound.** Starting at compelled roots, conditionally activate an owned child only when it divides the actual odd divisor-sum output of its active parent; then the child’s full component is compelled to at least the outgoing valuation. No child is shared, no root has a parent, no fixed or banned vertex is admitted, and every vertex reaches a root along its parent chain. For every active vertex pay its own power and the odd output remaining after stripping *all* possible forest/fixed/D/present bases. These surviving output factors multiply even across sources, since the product of their odd divisor sums divides `N` by perfection. They cannot overlap any paid vertex power. There is at most one Euler component; keeping both `no Euler` and `at most one Euler` subtree minima covers also Euler outside the forest. Reject actual outputs containing a banned prime. At the forest roots multiply in `X` and any uncharged `D`. The [Compose checker](../../Nov25/Compose/Compose.py) includes capped-head bare-power tails; the [second implementation](Exhaustive.py) has **no head truncation**, testing every parity-compatible exponent until its bare power dominates the best relevant price, while capping intermediate costs only at `B+1`. Both independently exceed `B` in all four cases. Reported logs are descriptive, never premises.
