"""Graft a donor forest for one (7,18) first value and evaluate the frozen-semantics bound."""
import gzip
import json
import sys
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'AstraFinalAfternoon2400/Overnight31Two'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
from Compose import State  # noqa: E402
from FastForest import FastForest  # noqa: E402
from PivotCheck import floor10, B  # noqa: E402

E, P = 18, 4534166740403
_ALL = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]
_adj = None
_ecpp = None


def bigpools():
    global _adj, _ecpp
    if _adj is None:
        _adj = json.loads(gzip.decompress((HERE / 'adj718.json.gz').read_bytes()))
    if _ecpp is None:
        _ecpp = json.loads(gzip.decompress((HERE / 'ecpp718.json.gz').read_bytes()))
    return _adj, _ecpp


def sig(z, h):
    return (z ** (h + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def state(h):
    return State([(7, E), (P, h)])


def dprime_factors(h):
    """Certified prime factors of D(h) known from the factorDB discovery pass."""
    data = json.loads((HERE / 'factoring718.json').read_text(encoding='utf-8'))
    import sympy
    facs = []
    for q, a in data[str(h)]['factors']:
        q = int(q)
        if q > 2 and q % 2 and sympy.isprime(q):
            facs.append((q, int(a)))
    return facs


def graft(h, head=128, extra_roots=(), use_pool=True):
    s = state(h)
    roots = {q for q, a in dprime_factors(h) if s.D % q == 0}
    roots |= {int(q) for q in extra_roots if s.D % int(q) == 0}
    if use_pool:
        adj, ecpp = bigpools()
        vertices = set(map(int, adj)) | {int(q) for q in ecpp}
        roots |= {q for q in vertices if q not in s.rows and q not in s.bad and s.D % q == 0}
    roots = sorted(q for q in roots if q not in s.rows and q not in s.bad)
    seen = set(roots)
    edges = []
    if use_pool:
        adj, _ = bigpools()
        changed = True
        while changed:
            changed = False
            for z in sorted(seen):
                for q in adj.get(str(z), ()):
                    q = int(q)
                    if q in seen or q in s.rows or q in s.bad:
                        continue
                    seen.add(q)
                    edges.append([q, z])
                    changed = True
    return s, roots, edges, head


def evaluate(h, head=128, extra_roots=(), use_pool=True, s=None, roots=None, edges=None):
    if s is None:
        s, roots, edges, head = graft(h, head, extra_roots, use_pool)
    ff = FastForest(s, roots, [tuple(e) for e in edges], head)
    v, mark = ff.lower()
    return v, mark, ff, (s, roots, edges, head)


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    hs = [int(x) for x in sys.argv[1:]] or _ALL
    for h in hs:
        s = state(h)
        for head in (128, 256, 512):
            v, mark, ff, info = evaluate(h, head)
            print('h=%2d head=%3d base_bits=%4d roots=%2d edges=%5d bound_bits=%5d floor=%d >B=%s' % (
                h, head, s.base.bit_length(), len(info[1]), len(info[2]), v.bit_length(),
                floor10(v), v > B), flush=True)
