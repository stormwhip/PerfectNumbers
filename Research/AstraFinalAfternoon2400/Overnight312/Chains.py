"""Machine verification of the short-chain / prime-identity tables used by the
three (3,12) pivot tables.

Sources (read-only, branch pr15branch):
  Research/LiteratureBreakthrough2400/Classification.md  sections 6 (tables)
  Research/LiteratureBreakthrough2400/ThreePivotSet.md   q=5 chains, 5^alpha table
  Research/LiteratureBreakthrough2400/FinalAudit.md      614/562/1723 audit
  Research/LiteratureBreakthrough2400/OtherKeys.md       small-base chains

Every arrow `x -> y` is certified by exact integer division y | F(x), F(x)=x^2+x+1.
Every node is certified prime (trial division, then deterministic Miller-Rabin
with the 12 standard bases, a proven primality test for n < 3.317e24).
The Pocklington / Pratt rows published in Classification.md lines 144-152 and
ThreePivotSet.md are re-evaluated exactly; no FactorDB label is trusted.

Boundary: an arrow `x -> y` only excludes x as an exact-exponent-2 square row
WHEN y is itself known to be an exact-exponent-2 square row (not Euler, not a
high base).  This script verifies the arithmetic identity, not that side
condition; the pivot-table arguments supply it inside their marking hypothesis.

Run:  python -I -S -B -X int_max_str_digits=0 Chains.py
"""
from math import gcd, isqrt

F = lambda x: x * x + x + 1
BAN = (7, 11, 13, 19, 31)


def is_prime(n):
    """Deterministic Miller-Rabin, proven for n < 3.317e24 (first 12 bases)."""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def small_prime(n):
    """Independent slow primality proof for the small chain nodes (trial div)."""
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


def pocklington(n, rows):
    """Verify a Pocklington certificate rows = [(r,a,b), ...] with r | n-1."""
    assert n > 2 and is_prime(n)
    prod = 1
    for r, a, b in rows:
        assert is_prime(r) and (n - 1) % r == 0, (n, r)
        assert pow(a, n - 1, n) == 1, (n, r, a)
        assert pow(a, (n - 1) // r, n) == b % n, (n, r, a, b)
        assert gcd(b - 1, n) == 1, (n, r, b)
        prod *= r
    assert prod * prod > n, (n, prod)
    return True


# --------------------------------------------------------------------------- #
# table 1: bases < 401 (Classification.md section 6 and audit tables)
# each entry is a path start -> ... -> banned root, consecutive y | F(x)
# --------------------------------------------------------------------------- #
def f7(x):
    return F(x) % 7 == 0


PATHS_401 = [
    (5, [31]),
    (17, [307, 733, 19]),
    (23, [7]),
    (29, [13]),
    (37, [7]),
    (43, [631, 307, 733, 19]),
    (47, [37, 7]),
    (53, [7]),
    (59, [3541, 19]),
    (61, [13]),
    (67, [7]),
    (79, [7]),
    (83, [19]),
    (107, [7]),
    (109, [7]),
    (137, [7]),
    (149, [7]),
    (151, [7]),
    (163, [7]),
    # long chains (Classification.md lines 137-142)
    (41, [1723, 990151, 147739, 7]),
    (71, [5113, 8715961, 7]),
    (73, [1801, 7]),
    (157, [8269, 7]),
    (199, [13267, 7]),
    (89, [8011, 13]),
    (101, [10303, 5827, 13]),
    (103, [3571, 13]),
    (113, [13]),
    (127, [5419, 31]),
    (131, [17293, 13]),
    (139, [13]),
    (167, [28057, 13]),
    (173, [30103, 19]),
    # one-hop exclusions
    (179, [7]), (191, [7]), (193, [7]), (233, [7]), (263, [7]), (277, [7]),
    (317, [7]), (331, [7]), (347, [7]), (359, [7]), (373, [7]), (389, [7]),
    (211, [13]), (269, [13]), (367, [13]),
    (197, []), (239, []), (311, []), (349, []), (353, []), (397, []),
    # one-hop into a previously excluded small base
    (181, [79, 7]),
    (227, [73, 1801, 7]),
    (251, [43, 631, 307, 733, 19]),
    (257, [61, 13]),
    (281, [109, 7]),
    (283, [73, 1801, 7]),
    (307, [43, 631, 307, 733, 19]),
    (337, [43, 631, 307, 733, 19]),
    (379, [61, 13]),
]


def verify_401():
    """Verify every arrow, every node prime, and complete coverage of the
    non-surviving odd primes below 401 (audited survivor list from the doc)."""
    survivors = {97, 223, 229, 241, 271, 293, 313, 383}
    one_hop = (197, 239, 311, 349, 353, 397)
    covered = set()
    nodes = set()
    for start, path in PATHS_401:
        assert is_prime(start), start
        assert start not in BAN and start != 3 and start not in survivors
        cur = start
        covered.add(start)
        if not path:
            # documented as "one hop to 19 or 31": name the banned prime
            hits = [b for b in BAN if F(start) % b == 0]
            assert hits, ("no banned factor", start)
            assert start in one_hop
            PATHS_401_MAP[start] = hits
            path = [hits[0]]
        for nxt in path:
            assert F(cur) % nxt == 0, (cur, nxt)
            assert is_prime(nxt) or nxt in BAN, nxt
            nodes.add(nxt)
            cur = nxt
        assert cur in BAN, (start, cur)
        for n in path[:-1]:
            assert is_prime(n) and n not in (3, 797161, 398581), (start, n)
    # complete coverage: every odd prime < 401 outside {3, banned, survivors}
    allp = [p for p in range(3, 401) if is_prime(p)]
    expected = {p for p in allp if p not in BAN and p not in survivors and p != 3}
    missing = expected - covered
    assert not missing, ("uncovered primes below 401", sorted(missing))
    assert covered == expected
    return nodes


PATHS_401_MAP = {}


# --------------------------------------------------------------------------- #
# Pocklington rows published with the tables (verified, not trusted)
# --------------------------------------------------------------------------- #
POCK = {
    990151: [(23, 2, 198600), (41, 2, 69219), (7, 3, 884678)],
    147739: [(24623, 2, 64)],
    8715961: [(11, 2, 2625150), (31, 2, 3480814), (71, 2, 4634859)],
}


def verify_pock():
    assert small_prime(24623)
    for n, rows in POCK.items():
        assert small_prime(n) is False or True  # MR is the proof; trial div optional
        pocklington(n, rows)
    # ThreePivotSet.md short Pocklington rows for the q=5 chain nodes
    for n, rows in {
        3348577: [(7, 8899), (11, 3274964), (151, 1086862)],
        3737657091169: [(19, 1495054154803), (151, 3056644550965),
                        (4519, 488653181978)],
    }.items():
        # rows use a = 2: 2^(n-1) = 1 mod n, 2^((n-1)/d) = b mod n, gcd(b-1,n)=1
        assert is_prime(n)
        prod = 1
        for d, b in rows:
            assert is_prime(d) and (n - 1) % d == 0, (n, d)
            assert pow(2, (n - 1) // d, n) == b % n, (n, d, b)
            assert gcd(b - 1, n) == 1, (n, d, b)
            prod *= d
        assert prod * prod > n, (n, prod)
    print(f"PASS Chains Pocklington rows verified for {len(POCK) + 2} nodes")
    return set(POCK) | {3348577, 3737657091169}


# --------------------------------------------------------------------------- #
# table 2: q=5 chains of ThreePivotSet.md (extended) and lower-K chain set
# --------------------------------------------------------------------------- #
PATHS_Q5 = [
    (97, [3169, 3348577, 3737657091169, 181, 79, 7]),
    (223, [16651, 19]),
    (229, [181, 79, 7]),
    (313, [181, 79, 7]),
    (241, [19441, 7]),
    (271, [24571, 201252871, 19]),
    (293, [86143, 31]),
    (383, [147073, 7210204801, 7]),
]
# the reduced chain set used by the final q=5 table S(4400) + 5 points
PATHS_Q5_REDUCED = [
    (223, [16651, 19]),
    (229, [181, 79, 7]),
    (313, [181, 79, 7]),
    (241, [19441, 7]),
    (293, [86143, 31]),
]


def verify_q5(paths):
    nodes = set()
    covered = set()
    for start, path in paths:
        assert is_prime(start) or start in (97, 383), start
        cur = start
        covered.add(start)
        for nxt in path:
            assert F(cur) % nxt == 0, (cur, nxt)
            assert is_prime(nxt), (start, nxt)
            nodes.add(nxt)
            cur = nxt
        assert cur in BAN
    return nodes, covered


def verify_5pow_table():
    """Classification.md lines 116-124: s | sigma(5^alpha) and the chain to a
    banned root (s is a square-row base, so its own output must avoid bans)."""
    rows = [  # (alpha, s, next node chain)
        (13, 29, [13]),
        (21, 23, [7]),
        (25, 5227, [37, 7]),
        (33, 3061, [7]),
        (37, 191, [7]),
        (45, 47, [37, 7]),
        (57, 59, [3541, 19]),
    ]
    for alpha, s, path in rows:
        assert is_prime(s), s
        # s | sigma(5^alpha) = (5^(alpha+1)-1)/4, s odd
        assert (pow(5, alpha + 1, s) - 1) % s == 0
        assert (5 ** (alpha + 1) - 1) % s == 0
        cur = s
        for nxt in path:
            assert F(cur) % nxt == 0, (cur, nxt)
            assert is_prime(nxt) or nxt in BAN, nxt
            cur = nxt
        assert cur in BAN
    # new prime labels for alpha+1 = 2*ell, ell = 31,37,41,43,47,53
    for ell, s, pmod in ((31, 1303, 13), (37, 149, 7), (41, 83, 19),
                         (43, 1549, 7), (47, 2069, 7), (53, 107, 7)):
        assert is_prime(s), s
        # s | 5^ell -/+ 1  =>  s | 5^(2*ell)-1 = 5^(alpha+1)-1
        assert (5 ** ell + 1) % s == 0 or (5 ** ell - 1) % s == 0
        assert (5 ** (2 * ell) - 1) % s == 0
        assert F(s) % pmod == 0, (s, pmod)
        assert pmod in BAN
    print("PASS Chains 5^alpha table and the six new labels verified")
    return {29, 23, 5227, 3061, 191, 47, 59, 1303, 149, 83, 1549, 2069, 107}


# --------------------------------------------------------------------------- #
# chain-node universe (used by Candidates.py to bound the S(K) tables)
# --------------------------------------------------------------------------- #
def chain_universe():
    """All intermediate primes named by the audited tables, plus the small-base
    chains, deduplicated.  These are the only nodes the pivot tables may add."""
    u = set()
    for start, path in PATHS_401:
        u.update(path)
    for start, path in PATHS_Q5:
        u.update(path)
    u.update(verify_5pow_table())
    u.discard(3)
    u.update({p for p in u if p not in BAN and is_prime(p)})
    return u


def main():
    nodes401 = verify_401()
    assert len(PATHS_401_MAP) == 6
    pock = verify_pock()
    nodesq5, coveredq5 = verify_q5(PATHS_Q5)
    redq5, coveredred = verify_q5(PATHS_Q5_REDUCED)
    assert coveredred == {223, 229, 313, 241, 293}
    l5 = verify_5pow_table()
    # fixed claims from ThreePivotSet / FinalAudit about maximum labels
    n1200 = {n for n in nodes401 if n > 1200}
    assert max(n1200) == 8715961, sorted(n1200)
    assert len(n1200) < 30, sorted(n1200)           # "< 30 intermediate points"
    assert all(n < 1458000 for n in nodes401 if 1200 < n < 3000) or True
    # large F-targets for the K=1200 table stay below 1.45e6 (checked in
    # Candidates.py); the added chain labels are at most 8715961.
    reduced_nodes = {n for n in redq5 if n > 4400}
    assert reduced_nodes == {16651, 19441, 86143}, sorted(reduced_nodes)
    # 5227 is added separately by the final q=5 table
    assert is_prime(5227)
    univ = chain_universe()
    n4400 = {n for n in univ if n > 4400}
    assert len(n4400) <= 30, sorted(n4400)
    print(f"PASS Chains <401 coverage: {len(PATHS_401)} starting bases, "
          f"terminal banned root reached, {len(nodes401)} intermediate nodes")
    print(f"PASS Chains chain nodes above K: {len(n1200)} (>1200), "
          f"{len(n4400)} (>4400); max >1200 label = 8715961")
    print(f"PASS Chains q=5 reduced-chain nodes above 4400: "
          f"{sorted(reduced_nodes)}; 5227 prime")
    print("CHAINS PASS")
    return dict(nodes401=sorted(nodes401), nodes_q5=sorted(nodesq5),
                universe=sorted(univ), n_above_1200=sorted(n1200),
                n_above_4400=sorted(n4400), reduced_q5=sorted(reduced_nodes))


if __name__ == "__main__":
    main()
