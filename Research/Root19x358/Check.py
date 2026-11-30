"""Replay the historical (19,358) cover and close its last three tips."""
import argparse
import gzip
import json
import sys
from functools import cache
from math import gcd, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
TWO_PIVOTS = HERE.parent / "UnifiedEvening2400/TwoPivots"
sys.path.insert(0, str(TWO_PIVOTS))
from VerifyAll import manifest, run1
from Verify import B, C, G, e, loadbook, p, rec, s, t

LARGE = 684285097785829340257
NEW_ROOTS = (50615359, 11594471443, LARGE)
ANCESTOR = [
    (19, 358), (38518547, 2), (1491133067, 2),
    (8584856467150423, 12),
    (324645287203809159386654709300291800177, 2),
    (211954071644251, 18), (184495308458869, 2), (1873, 2),
]
OTHER = [
    (19, 358), (38518547, 2), (1491133067, 2),
    (8584856467150423, 2),
    (53059582837706587762815101677, 2),
    (406637919615105667311404231985953659991905147, 4),
]


def coverage(ledger):
    assert (p, e, s, t) == (19, 358, 38518547, 1491133067)
    assert ledger["open"]["19"] == [[2, 2]]
    base = [(p, e), (s, 2), (t, 2)]
    excluded, tips = [], []
    for path, leaf in ledger["last_children"]["2,2"].items():
        prefix = base + [tuple(map(int, x.split(":"))) for x in path.split("/")]
        for f in leaf["open"]:
            rows = prefix + [(leaf["z"], f)]
            (excluded if rows[:len(OTHER)] == OTHER else tips).append(rows)
    assert len(excluded) == 3
    assert sorted(tips) == [ANCESTOR + [(463, f)] for f in (2, 4, 8)]

    # The other three tips share these compulsory support primes.
    emission = prod(G(q, f) for q, f in OTHER)
    ordinary, support = (3, 7, 11), (37, 181)
    assert all(C.pc.prime64(q) and emission % q == 0
               and q not in dict(OTHER) for q in ordinary + support)
    assert all(q % 4 == 3 for q in ordinary)
    num = 20 * prod(G(q, 2) for q in ordinary) * prod(q + 1 for q in support)
    den = 19 * prod(q*q for q in ordinary) * prod(support)
    assert num * 2431011 == den * 4880720 and num > 2 * den
    return sorted(tips)


def prove_large_prime():
    # Full n-1 factorization and Lucas witnesses, checked with exact modular powers.
    factors = {2: 5, 3: 2, 41: 1, 141481: 1, 409602517147: 1}
    assert prod(q**f for q, f in factors.items()) == LARGE - 1
    for q in factors:
        assert C.pc.prime64(q)
        assert any(pow(a, LARGE - 1, LARGE) == 1
                   and gcd(pow(a, (LARGE - 1)//q, LARGE) - 1, LARGE) == 1
                   for a in range(2, 100))


def inherited_edges(tips):
    node = tips["cases"]["2,2"]
    for q, f in ANCESTOR[3:]:
        assert node["z"] == q
        node = node["child"][str(f)]
    assert node["z"] == 463 and node["OPEN"] == [2, 4, 8]
    # The adjacent exponent-14 graph is merely a pool of prime candidates.
    return node["child"]["14"]


def verify_tips(ledger):
    pack = json.loads(gzip.decompress((TWO_PIVOTS / "GridTips.json.gz").read_bytes()))
    _, archived_prime = loadbook(pack)
    prove_large_prime()
    assert G(324645287203809159386654709300291800177, 2) % (50615359 * 11594471443) == 0
    assert G(184495308458869, 2) % LARGE == 0

    @cache
    def prime(q):
        return q == LARGE or archived_prime(q)

    source = inherited_edges(pack)
    for rows in coverage(ledger):
        state = C.State(rows)
        assert not state.conflict and not state.fixed_euler
        assert C.valuation(state.S, t) == 1
        assert all(state.D % q == 0 for q in NEW_ROOTS)

        pool = set(source["roots"]) | {q for q, _ in source["owners"]}
        pool.update(NEW_ROOTS)
        # Supplemental small prime candidates. All are checked below on the exact tip.
        pool.update((109, 379, 44497, 1786357, 4639))
        roots = sorted(q for q in pool if state.D % q == 0)
        edges = []
        reached = set(roots)
        pending = [tuple(pair) for pair in source["owners"] if pair[0] not in reached]
        while pending:
            level = [(q, parent) for q, parent in pending if parent in reached]
            if not level:
                break
            edges.extend(level)
            reached.update(q for q, _ in level)
            pending = [(q, parent) for q, parent in pending if q not in reached]

        C.validate_forest(state, roots, edges, source["head"], prime)
        # The historical source lemma forces t | (Euler prime + 1).
        assert all(q % 4 != 1 or (q + 1) % t != 0 for q in reached)
        state.fixed_euler = True
        bound = C.Forest(state, roots, edges, source["head"]).lower()[0]
        assert bound == rec(rows, roots, edges, source["head"])
        assert bound > B
        f = rows[-1][1]
        floor = len(str(bound)) - 1
        assert floor == {2: 2461, 4: 2491, 8: 2523}[f]
        print(f"v_463={f}: floor log10(lower bound)={floor}; "
              f"{len(roots)} roots, {len(edges)} edges", flush=True)


def main():
    if not __debug__:
        raise SystemExit("assertion-enabled Python required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tips-only", action="store_true", help="check only the final overlay")
    args = parser.parse_args()
    ledger = manifest()
    if not args.tips_only:
        assert run1(19) == (19, 1, 968)
    verify_tips(ledger)
    if not args.tips_only:
        print("PASS (19,358): no remaining cells or tips", flush=True)


if __name__ == "__main__":
    main()
