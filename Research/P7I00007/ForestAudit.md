# Independent verdict: h = 58 verified

**Scope.** There is no odd perfect `N ≤ B = 10^2400` in canonical shard `P7_I00007` with both `7^18` and `P^58` exact, `P = 4534166740403`. This is one first fiber, not a closure of the whole key and not a divisibility lift. The [ledger](../../StudyDec02/Key11x6/OpenFrontier.json) maps the key and singleton shard in both directions. The canonical [priority](../GeminiFrontier/November28/Submitted.py#L28) and [ban rule](../GeminiFrontier/November28/Submitted.py#L63-L65) give `19 ∤ N`.

**Cold verification.** Run `python -I -S -B Research/P7I00007/CheckForest.py`. The [independent checker](CheckForest.py) imports only the standard library; it imports neither candidate code nor repository arithmetic or primality routines. Its only non-ledger inputs are the [edges and Pocklington witnesses](Forest/Grown.json), and the ECPP rows of the [historical packet](../FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json) and [registry](../Dec04Frontier2400/LowKeys/Registry.json). It does not trust deductions in those files (including historical owners, reported mass, closed flags or `seen`). Audited edge packet SHA-256: `06740da0b797b7e366d4dd8f53e82b5bdc462284262bfbf1be1311881be0e64b`.

| Recomputed quantity | Result |
|---|---:|
| Reachable vertices / nonroot edges | 483 / 481 |
| Even exponents through raw size tail, all vertices | 106978 |
| Distinct direct MR64 / ECPP-chain / recursive Pocklington subjects | 516 / 55 / 15 |
| Root price logs, base 10 (`419`, satellite) | 110.139215411732, 174.647788420830 |
| Combined pure mass log | **284.787003832562** |
| Weakest of 28 split tests `(i,u)=(51,6)` | threshold log 283.383683718595, factor **25.311630** |
| Weakest of 7 geometric tests `i=51` | threshold log 283.508622455203, factor **18.983723** |

All pass/fail comparisons use integers or exact rational numbers; logs are display only.

## From the canonical root to the windows

Let `X=7^18 P^58`, `F=σ(P^58)`, `D=419 F`, `s=1657512883366138664291`, `A=F/s`. Recompute `σ(7^18)=419P`, `σ(X)=PD`, `gcd(X,D)=1`, `419∤F`, `s∤A`. Thus `D | N` by `σ(N)=2N` and oddness. Both forest roots occur exactly once in **D**, not necessarily in **N**. Both fixed bases are `3 mod 4`, hence ordinary. Write the Euler component as `q^α`, `α=4k+1`, `q≡1 mod 4`. LTE is not needed for its linear factor: `σ(q^α)=(q+1)σ_geom(q²,2k)`, where `σ_geom(b,e)=1+…+b^e`. Put `i=v_P(q+1)`. Exactly 57 units of `P` must be supplied outside `σ(X)`; hence `0≤i≤57`. Oddness gives `q≥Q=max(5,2P^i−1)`.

For every other atom `b^e` (ordinary prime or the one possible Euler square base), `e` is even, `e+1≤5031<P` by `3^5031>B`. To supply `P`, `b=0,1 mod P` are impossible, and the exact order `o` must divide both `e+1` and `P−1`. The checked factorization `P−1=2·13·19·15913·576791` leaves `o=13,19,247`. LTE gives `v_P(σ_geom(b,e))=v_P(b^o−1)`, with no extra factor from the index. In particular `e≥o−1≥12` for every actual supplying exponent. If `b^(o−1)<P^(12v)` for a capped valuation `v≤57`, then `b<P^v` and `b<P^ceil(12·57/(o−1))`. All such bases therefore occur as an actual least residue by depth `min(v,ceil(12·57/(o−1)))`. A verified primitive root produces every primitive class modulo `P`, each uniquely Newton-lifted because `P∤o b`. Each candidate is tested as a possible prime **or square of a possible Euler prime**; failed Fermat tests exclude primes, never establish them. The only possible loss has `(v,o−1)=(9,12)` and the checker prints the actual base. Distinct bases occur once, so charging its single rational loss `U=max(1,P^(12·min(9,57−i))/b^12)` suffices. The necessary inequality `X Q P^(12(57−i))≤ B U`, tested also at `i=0`, leaves exactly `51,…,57`. With outstanding demand at most six, the same exact enumeration gives **no loss**.

For these windows `q>419`, `q≡−1 mod P`. Quadratic reciprocity gives `(P/q)=(q/P)=−1`. If `q | F`, then `P^59≡1 mod q`, so `P` has odd order and is a square modulo `q`, contradiction. Thus `q∤D` and `XDq^α | N`. For each surviving `i`, `XDQ^5>B` rules out all `α≥5`, leaving `α=1` exactly.

## The overlap that makes the product legal

Some ordinary exact component `r^g` supplies `q`: neither fixed row does, and `σ(q)=q+1` does not. The following applies to **each** possible supplier, for every even `g≥2`. It is exterior to `Xq`. Set `H=gcd(r^g,D)` and `d=v_r(D)`. From `q≤σ(r^g)<3r^g/2` and `XDq r^g/H | N` one gets `H>2XDQ²/(3B)`. If `d≤1`, then `H≤r` and `r^g/H≥r≥H`. Therefore `B≥XDQ H>2(XDQ)(XDQ²)/(3B)`, contradicted by an integer comparison in each window. Hence `d≥2`; since `419,s` occur singly in `D`, **`r² | A`**. This handles even suppliers coinciding with the known roots and all multiplicities, without assuming squarefreeness or factoring `A`. No forest base divides `A`, so no realized forest component can emit `q`. The check `z^247 ≠ 1 mod P` rules out all three possible ordinary supplier orders; hence no forest component emits `P` either. Also each listed `z<Q`, excluding confusion with the Euler base.

## Independent conditional mass

All vertex primes are proved (deterministic seven-witness MR strictly below `2^64`; otherwise ECPP or recursive Pocklington). For ECPP the implementation uses right-to-left multiplication, affine slopes with unit denominators, nonsingular reduction, a nonidentity affine point killed by the next prime, and the strict Hasse threshold at each descent. If the modulus were composite, its least prime factor would contradict Hasse. Pocklington checks distinct prime factors and powers dividing `n−1`, per-factor witnesses, and `F_known²>n`.

Each vertex has a unique owner, is reachable from exactly one root, and differs from both fixed primes and `2,19,q`. Consider a putative completion, start at both compelled roots, and descend only along edges whose child divides the actual parent's divisor sum. An ordinary odd child dividing that sum divides `N`; conditional choice of children is essential. Define `W` to be the product of the full actual components of these reached bases. There is no claim that all 483 must occur. Their unique ownership makes branch products disjoint. To lower-bound `W`, for each vertex the checker enumerates **all** even `e≥2` through `z^e≤B` (larger exponents impossible), ignoring any head lists or optimum-derived stopping rules. Reject if `19 | σ(z^e)`. For each listed child multiply its lower price iff `c | σ(z^e)`. Independent modular arithmetic finds the first odd index `e+1` with this divisibility, then marks all odd multiples: the relevant period is `ord_c(z)` if `z≠1 mod c`, or `c` if `z≡1 mod c`. For `c=z`, none exist. Thus every exponent is priced using exactly its applicable divisibility exceptions. Taking the bottom-up minimum and multiplying only the two root prices gives `W≥M` (not `M|W`).

## Two strict endgames

* **28 exact pairs.** Choose one ordinary `q` supplier `r^g`. Let `u=v_P(σ(r^g))` and `t=57−i−u`; include **all** `0≤u≤57−i`, including zero and full supply. The divisibility `qP^u | σ(r^g)` gives `r^g>2qP^u/3`. The remaining `t` units come from other ordinary bases distinct from `X,q,r` and from the entire realized forest. Those bases cost at least `P^(12t)` by the loss-free six-unit calculation. Thus `3N>2 X M Q² P^(u+12t)`; the right side exceeds `3B` in every pair. This does not multiply a compulsory cofactor containing a supplier by that same supplier's cost.
* **Geometric alternative.** Write `N=X q W Y` with full exact disjoint components. Regardless of supplier identity or `u`, `qP^(57−i) | σ(Y)`: the exclusions above remove both channels from `W`. Since abundancy is multiplicative and each removed factor has abundancy greater than one, `σ(Y)/Y < σ(N)/N=2`. Hence `2N > X M Q² P^(57−i)`. This alone closes all seven windows. The `12` price is not needed for this **endgame**; it was used upstream to establish the windows. The weaker constant 1/2 instead of 2/3 costs only `log10(4/3)` at the limiting row.
