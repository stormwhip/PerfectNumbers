"""Cold support-aware replay for (11,16) fiber f=2 (unconditional 5 not dividing N)."""
import argparse, gzip, hashlib, json, math, sys, time
from pathlib import Path
from fractions import Fraction
from functools import cache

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


def check(raw):
    d = json.loads(gzip.decompress(raw))
    assert set(d) == {"key", "f", "absent", "cert", "ecpp"}
    assert tuple(d["key"]) == (11, 16) and d["f"] == 2 and d["absent"] == [5]
    book = d["ecpp"]
    used = set()

    @cache
    def prime(q):
        assert type(q) == int and q > 2
        n = q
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

    # Arithmetic premise: sigma(11^16) = T, and 3, 31, 37 | sigma(T^2).
    assert prime(11) and prime(T) and V.sigma(11, 16) == T
    assert all(prime(p) for p in (3, 5, 13, 31, 37))
    assert V.sigma(T, 2) % (3 * 31 * 37) == 0 and V.sigma(3, 2) == 13
    # 3 = 31 = 3 mod 4 => v_3(N) >= 2 and v_31(N) >= 2 are even.
    # If 5 | N:
    #   Case v_3 = 2: forced 13 = sigma(3^2) | N; even conservatively taking 5^1, 13^1, 37^1:
    assert ratio(11, 16) * ratio(3, 2) * ratio(5, 1) * ratio(13, 1) * ratio(31, 2) * ratio(37, 1) > 2
    #   Case v_3 >= 4: even conservatively taking 5^1, 37^1:
    assert ratio(11, 16) * ratio(3, 4) * ratio(5, 1) * ratio(31, 2) * ratio(37, 1) > 2
    # Hence 5 does not divide N unconditionally!

    c = d["cert"]
    assert set(c) == {"method", "roots", "owners", "head", "floor"} and c["method"] == "forest"
    rows = [(11, 16), (T, 2)]
    rr, es, h = c["roots"], c["owners"], c["head"]
    s = V.C.State(rows, absent=(5,))
    ss = I.State(rows, absent=(5,))
    assert not s.conflict and not ss.conflict and s.D == ss.D and s.X == ss.X
    V.C.validate_forest(s, rr, es, h, prime)
    assert I.validate_shape(ss, rr, es, h)
    x = V.C.Forest(s, rr, es, h).lower()[0]
    assert x == I.forest_lower_indep(ss, rr, dict(es), h) > V.B and V.floor10(x) == c["floor"]
    assert used == set(book)
    return dict(
        key=[11, 16],
        whole=[2],
        absent=[5],
        floor=c["floor"],
        strict=True,
        edges=len(es),
        ecpp=len(used),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path, nargs="?", default=H / "Fiber2x11x16.json.gz")
    a = p.parse_args()
    t = time.process_time()
    w = time.monotonic()
    out = check(a.file.read_bytes())
    print(json.dumps(dict(**out, cpu=round(time.process_time() - t, 3), wall=round(time.monotonic() - w, 3)), indent=2))
