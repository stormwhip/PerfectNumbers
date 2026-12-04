# Exterior Euler exponents on the eight high fibers

Scope: an odd perfect number at most B=10^2400, exact 7^18 and P^h, 19 absent. Write X=7^18 P^h, T=σ(X), D=T/gcd(T,X). In each listed fiber T=P D, gcd(D,X)=1. The prime P and its primitive root are verified by Lucas order with the full factorization of P−1. For Euler q^α, α=4k+1, let i=v_P(q+1). Exactly h−1 units of P must be supplied beyond X. Since q=1 mod 4, q≥a=max(5,2P^i−1). This includes i=0.

**Atom bound before locating Euler.** Write σ(q^α)=(q+1)G(q²,2k), G(b,e)=1+…+b^e. The remaining ordinary primes and the possible square base q² are all different; the latter costs (q²)^(2k), in addition to the separate q. Each supplying atom has e even, e+1≤5031<P. Order one gives G(b,e)≡e+1≠0; b≡0 gives G≡1. Otherwise exact order o divides both e+1 and P−1, so o∈{13,19,247}, and v=v_P(G(b,e))=v_P(b^o−1) by LTE. In particular e≥o−1≥12. For each possible base b, take the greatest ratio P^(12v)/b^(o−1) above 1, with v capped by the scope's total demand. The product U over distinct bases safely pays for all deficits. Compositeness witnesses must not discard possible prime squares. No primality of *retained* candidates is required.

[Windows.py](Windows.py) enumerates all primitive order-o roots at each lifting depth. A deficit implies b<P^v. At depth min(v,ceil(12·57/(o−1))) its least positive residue therefore equals b itself, including the truncated deep case. Simple roots lift uniquely (P∤o). The generating program keeps all odd possible prime or prime-square bases not rigorously disqualified; the independent [checker](CheckWindows.py) uses the separately reviewed full-order root generator, square-base filter and exact state accounting of [Submitted.py](../GeminiFrontier/November28/Submitted.py). It compares the exact rational U, exceptions and every (i,α) set, not just totals. Experiments with general dual prices are not premises here.

First apply X a P^[12(h−1−i)]/U≤B. On every surviving i, i≥1. Then (P/q)=(q/P)=(−1/P)=−1 by reciprocity; q|σ(P^h) would force odd order dividing h+1, hence (P/q)=+1. Also q>419. Thus q∤T, so X D q^α divides N. Once q≡−1 mod P is known, G(q²,2k)≡2k+1≠0 mod P. **All c=h−1−i outstanding units must now come from ordinary rows, even when α>1.**

**Second independent cut, using supply of the Euler power itself.** Put R=N/(X q^α). Then q^α P^c divides σ(R): neither X nor q supplies q, and the preceding accounting is exact at P. As σ(N)=T σ(q^α) σ(R)=2N, a necessary condition is T a^(2α) P^c ≤ 2B (indeed σ(q^α)>q^α). This is not a product of two mass bounds on R. We intersect it with X D a^α≤B and X a^α P^(12c)/U≤B, keeping all equality endpoints. The stronger second price uses only ordinary atoms but may conservatively keep the square-atom deficit. The α tail stops by monotonicity or 3^5031>B. No assumptions on the factorization of D.

|h|possible i (inclusive)|possible α|
|---:|---:|---|
|22|8–21|1 throughout; also 5 at 13,14,15,16|
|28|15–27|1|
|30|18–29|1|
|36|25–35|1|
|40|30–39|1|
|42|32–41|1|
|46|37–45|1|
|58|51–57|1|

These are necessary pairs for this filter, not examples or whole-fiber exclusions. In particular the report's outer-once conclusion extends to 28 and 30 without deleting Euler cases from a pricing kernel. Independently, if 3 and 5 were both present, 3 could not be Euler, and I(N)≥I(7^18)(13/9)(6/5)>2 by integer comparison. Thus the disjoint support cases are (3 only), (5 only), (neither), with 7 fixed throughout.
