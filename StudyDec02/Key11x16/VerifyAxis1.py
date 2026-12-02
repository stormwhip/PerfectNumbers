"""Cold offline replay for (11,16) fiber f=1 (Euler T, pivot P12=239337374873, exact 3/5 abundancy split)."""
import argparse, gzip, hashlib, json, sys, time
from pathlib import Path
from fractions import Fraction
from functools import cache
from math import prod

H = Path(__file__).resolve().parent
R = H.parents[1]
sys.path.insert(0, str(R / "Research/CrossKeys2400"))
import Verify as V
sys.path.insert(0, str(R / "Research/GeminiMorning2400/Key11x6"))
import Verify11x6 as I

if not __debug__:
    raise RuntimeError("assertions required")
sys.set_int_max_str_digits(0)
V.bind(R)
T = V.PIVOTS[11, 16]
P12 = 239337374873


def check(raw):
    d = json.loads(gzip.decompress(raw))
    assert set(d) == {"key", "first", "pivot", "tail", "edges", "cases", "ecpp"}
    assert tuple(d["key"]) == (11, 16) and d["first"] == 1 and d["pivot"] == P12
    book = d["ecpp"]
    used = set()
    edges = d["edges"]
    assert len(set(map(tuple, edges))) == len(edges)
    live = set()

    @cache
    def prime(z):
        assert type(z) == int and z > 2
        n = z
        if n >= 2**64:
            used.add(str(n))
            chain = book[str(n)]
            assert chain
            for row in chain:
                assert row[0] == n
                n = V.PrimeCheck.level(*row)
                assert n == V.C.pc.level(*row)
        assert V.PrimeCheck.prime64(n) and V.C.pc.prime64(n)
        return True

    def ratio(q, k):
        return Fraction(V.sigma(q, k), q**k)

    # Verify f=1 Euler premise & exact 3/5 abundancy mutual exclusion:
    # T = 1 mod 4 occupies the unique Euler slot, so every other prime has even exponent >= 2.
    # (T+1)/2 = 23 * 4591 * P12, so 23, 4591, P12 divide N with even exponents >= 2.
    assert prime(11) and prime(T) and V.sigma(11, 16) == T and T % 4 == 1
    assert all(prime(p) for p in (3, 5, 13, 23, 4591, P12))
    assert (T + 1) == 2 * 23 * 4591 * P12 and V.sigma(3, 2) == 13
    # If both 3 | N and 5 | N (both with even exponents >= 2):
    assert ratio(11, 16) * ratio(T, 1) * ratio(23, 2) * ratio(4591, 2) * ratio(P12, 2) * ratio(3, 2) * ratio(5, 2) * ratio(13, 2) > 2
    assert ratio(11, 16) * ratio(T, 1) * ratio(23, 2) * ratio(4591, 2) * ratio(P12, 2) * ratio(3, 4) * ratio(5, 2) > 2
    # Hence at every legal f=1 state, either 3 does not divide N, OR (3 | N and 5 does not divide N)!

    rows0 = [(11, 16), (T, 1)]
    ks, tail = V.children(rows0, P12)
    assert tail == d["tail"] and set(d["cases"]) == {str(k) for k in ks}

    def check_forest(rows, leaf, absent=(), present=()):
        assert set(leaf) == {"method", "head", "floor", "roots", "edge_ix"} and leaf["method"] == "forest"
        s = V.C.State(rows, absent=absent, present=present)
        ss = I.State(rows, absent=absent, present=present)
        assert not s.conflict and not ss.conflict and s.D == ss.D and s.X == ss.X
        ix = leaf["edge_ix"]
        assert all(type(i) == int and 0 <= i < len(edges) for i in ix)
        es = [edges[i] for i in ix]
        live.update(ix)
        rr, h = leaf["roots"], leaf["head"]
        V.C.validate_forest(s, rr, es, h, prime)
        assert I.validate_shape(ss, rr, es, h)
        v = V.C.Forest(s, rr, es, h).lower()[0]
        assert v == I.forest_lower_indep(ss, rr, dict(es), h) > V.B and V.floor10(v) == leaf["floor"]
        return leaf["floor"]

    def check_node(rows, node, absent=(), present=()):
        m = node["method"]
        if m == "forest":
            return check_forest(rows, node, absent, present)
        if m == "ordinary35":
            assert not absent and not present
            X, D, h, _, con = V.state(rows)
            assert not con and h == 1 and D % 3 == 0 and D % 5 == 0
            return None
        if m == "split35":
            assert not absent and not present and set(node) == {"method", "no3", "has3_no5"}
            f1 = check_node(rows, node["no3"], absent=(3,), present=())
            f2 = check_node(rows, node["has3_no5"], absent=(5,), present=(3,))
            return min(x for x in (f1, f2) if x is not None)
        if m == "split":
            assert set(node) == {"method", "pivot", "tail", "cases"}
            piv = node["pivot"]
            assert prime(piv)
            sub_ks, sub_tail = V.children(rows, piv)
            assert sub_tail == node["tail"] and set(node["cases"]) == {str(kk) for kk in sub_ks}
            fls = [check_node(rows + [(piv, kk)], node["cases"][str(kk)], absent, present) for kk in sub_ks]
            fls = [x for x in fls if x is not None]
            return min(fls) if fls else None
        raise AssertionError(f"unknown method {m}")

    floors = {}
    for k in ks:
        floors[k] = check_node(rows0 + [(P12, k)], d["cases"][str(k)])

    assert live == set(range(len(edges)))
    assert used == set(book)
    num_floors = [v for v in floors.values() if v is not None]
    return dict(
        key=[11, 16],
        whole=[1],
        pivot=P12,
        domain_size=len(ks),
        tail=tail,
        min_floor=min(num_floors),
        unique_edges=len(edges),
        ecpp=len(used),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path, nargs="?", default=H / "Fiber1x11x16.json.gz")
    a = p.parse_args()
    t = time.process_time()
    w = time.monotonic()
    out = check(a.file.read_bytes())
    print(json.dumps(dict(**out, cpu=round(time.process_time() - t, 3), wall=round(time.monotonic() - w, 3)), indent=2))
