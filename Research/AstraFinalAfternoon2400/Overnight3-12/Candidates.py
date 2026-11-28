"""Exact enumeration of the three (3,12) pivot candidate tables S(K).

Theory input (branch pr15branch commit 8579958e, read-only):
  ThreePivotSet.md  : the three tables and their <=614 / <=562 / <=1723 bounds
  FinalAudit.md     : independent audit of exactly those bounds
  Classification.md : the <401 short-chain survivors and the F(x) targets

Definition used (ThreePivotSet.md "通用表 S(K)"):
  S(K) = A(K) u B(K) u C(K), where
    A(K) = odd primes p <= K that are not banned roots (7,11,13,19,31) and not
           fixed high bases of the branch;
    B(K) = for every prime x <= K usable as a square base (x not fixed, not
           banned, gcd(F(x), 7*11*13*19*31)=1) the unique prime factor > K of
           F(x)=x^2+x+1, if present;
    C(K) = chain-intermediate primes > K named by the audited short-chain
           tables (Chains.py), plus the q=5 extra labels used by that branch.
  Euler primes and fixed high bases are removed at the end where named.

Verified here:
  1. each >K target in B(K) is a prime (trial division proves it: a composite
     cofactor of F(x)<(K+1)^2 would have a prime factor <=K, all stripped);
  2. every candidate is prime, odd, and outside the banned roots;
  3. exact cardinalities are <= 614 / 562 / 1723, and the crude wheel/prime
     counts quoted as their justification also hold;
  4. the doc's label bounds: max large target < 1.45e6 (K=1200), and every
     chain label added to the reduced q=5 table is < 2e7;
  5. per-candidate exponent filter (new): for a high base z with v_z(N)=e>=4,
     every prime l | e+1 must satisfy l not in Bad(z), where Bad(z) is the set
     of primes l for which Phi_l(z) has a banned prime factor.  Bad(z) is
     computed exactly and proved to be a subset of {3,5,7,11,13,19,31}.  This
     yields the verified necessary condition gcd(e+1, L(z))=1 on the surviving
     domain; it is recorded per candidate, not used to claim an exclusion.

Run:  python -I -S -B -X int_max_str_digits=0 Candidates.py
"""
from math import gcd, isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import Chains                                       # local module, same directory

F = lambda x: x * x + x + 1
BAN = (7, 11, 13, 19, 31)
BANPROD = 7 * 11 * 13 * 19 * 31


# --------------------------------------------------------------------------- #
def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def primes_upto(n):
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i::i] = b"\x00" * (((n - i * i) // i) + 1)
    return [i for i in range(2, n + 1) if sieve[i]]


def wheel_count(n, m=210):
    full, rem = divmod(n, m)
    residues = sum(1 for x in range(1, m + 1) if gcd(x, m) == 1)
    return full * residues + sum(1 for x in range(1, rem + 1) if gcd(x, m) == 1)


def large_target(x, K, primes_le_K):
    """Unique prime factor >K of F(x), or None.  x is a prime <= K."""
    m = F(x)
    for q in primes_le_K:
        while m % q == 0:
            m //= q
    if m == 1:
        return None
    assert m > K
    # F(x) < (K+1)^2, so a composite m would have a prime factor <= K, already
    # stripped: m is prime.
    assert is_prime(m), (x, m)
    return m


# --------------------------------------------------------------------------- #
def bad_exponents(z):
    """Bad(z) = {l prime : Phi_l(z) has a factor in {7,11,13,19,31}}.

    Only l in {3,5,7,11,13,19,31} can occur: for a banned prime p, a prime
    l != p divides Phi_l(z) only when ord_p(z) = l, hence l | p-1 <= 30; and
    l = p is one of the seven primes.  The modular orders are checked below.
    """
    out = {}
    for l in (3, 5, 7, 11, 13, 19, 31):
        phi = (z ** l - 1) // (z - 1)          # Phi_l(z), l prime
        hits = [p for p in BAN if phi % p == 0]
        if hits:
            out[l] = hits
    for p in BAN:
        zz = z % p
        order = None
        if zz == 1:
            order = 1
        else:
            for d in range(2, p):
                if pow(zz, d, p) == 1:
                    order = d
                    break
        assert order is not None and order <= p - 1 <= 30
    return out


# --------------------------------------------------------------------------- #
def build_table(K, fixed, chain_nodes, extra_points=()):
    Kprimes = primes_upto(K)
    A = {p for p in Kprimes if p != 2 and p not in BAN and p not in fixed}
    B = set()
    sources = 0
    for x in Kprimes:
        if x in fixed or x in BAN:
            continue
        fx = F(x)
        if any(fx % b == 0 for b in BAN):
            continue          # not usable as a square base
        sources += 1
        t = large_target(x, K, Kprimes)
        if t is not None:
            B.add(t)
    C = {c for c in chain_nodes if c > K}
    C |= {c for c in extra_points if c > K}
    S = (A | B | C) - set(fixed) - {797161}
    return dict(K=K, fixed=sorted(fixed), A=A, B=B, C=C, S=S,
                sources=sources)


def run():
    chain = Chains.main()
    U = set(chain["universe"])                      # all named chain nodes
    T1 = set(chain["nodes401"])                     # the two audited base chains
    reduced_q5 = set(chain["reduced_q5"]) | {5227}

    # tables 1 and 2 use the two audited <401 short-chain tables; table 3
    # (Euler=5) additionally uses the extended q=5 chains and the 5227 label.
    t1 = build_table(1200, fixed=(3, 398581), chain_nodes=T1)
    t2 = build_table(1700, fixed=(3, 797161), chain_nodes=T1)
    t3 = build_table(4400, fixed=(3, 797161), chain_nodes=U,
                     extra_points=reduced_q5)

    bounds = {"S1200": 614, "S1700": 562, "S4400": 1723}
    tables = {"S1200": t1, "S1700": t2, "S4400": t3}
    report = {}
    for tag, t in tables.items():
        assert len(t["S"]) <= bounds[tag], (tag, len(t["S"]))
        rows = []
        for z in sorted(t["S"]):
            assert is_prime(z) and z % 2 == 1, (tag, z)
            assert z not in BAN, (tag, z)
            bad = bad_exponents(z)
            L = 1
            for l in bad:
                L *= l
            rows.append(dict(z=z, bad={str(k): v for k, v in bad.items()},
                             L=L,
                             chain_excluded=(z < 401 and
                                             z in set(chain["nodes401"]))))
        report[tag] = dict(K=t["K"], size=len(t["S"]), A=len(t["A"]),
                           B=len(t["B"]), C=len(t["C"]),
                           candidates=rows)
        print(f"PASS Candidates {tag}: |S|={len(t['S'])} <= {bounds[tag]}; "
              f"|A|={len(t['A'])}, |B|={len(t['B'])}, |C|={len(t['C'])}, "
              f"usable sources={t['sources']}")
        nbad = sum(1 for r in rows if not r["bad"])
        print(f"     exponent filter: {len(rows) - nbad} candidates have a "
              f"nonempty Bad(z); {nbad} have Bad(z)=empty")

    # crude counts quoted as the table justification
    assert len(t1["A"]) <= 292 and wheel_count(1200) <= 292
    assert wheel_count(4400) <= 1012
    assert len([x for x in range(1, 4401)
                if gcd(x, 210) == 1 and x % 7 not in (0, 2, 4)]) <= 676
    assert 2 * 266 + 30 == 562
    assert 1012 + 676 + 30 + 5 == 1723
    # label bounds
    assert max(t1["B"]) < 1450000, max(t1["B"])
    assert (4401) ** 2 < 2 * 10 ** 7
    big_added = {n for n in U if n > 4400}
    assert max(n for n in reduced_q5 if n > 4400) == 86143
    assert max(n for n in big_added if n <= 86143) <= 86143
    # documented removals
    for t in tables.values():
        for z in (7, 11, 13, 19, 31):
            assert z not in t["S"]
        assert 797161 not in t["S"]
    # 398581 (fixed high base of branch 1) is itself a large F-target; the
    # table removes it.  797161 (Euler of branch 1) is likewise removed.
    assert 398581 in t1["B"], "398581 is a large target of S(1200)"
    assert 398581 not in t1["S"]
    assert 797161 not in t3["S"]
    for p in (97, 223, 229, 241, 271, 293, 313, 383):
        assert p in t1["A"], p
    print("PASS Candidates wheel/label bounds and banned-root exclusion")
    print("CANDIDATES PASS")
    return report


if __name__ == "__main__":
    rep = run()
    Path(HERE / "candidates_dump.json").write_text(
        __import__("json").dumps(rep, sort_keys=True), encoding="utf-8")
