"""Head sweep: smaller head is sound and can only tighten the forest bound."""
import gzip
import json
import sys
import time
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


def load_pool():
    adj = json.loads(gzip.decompress((HERE / 'adj718.json.gz').read_bytes()))
    return adj


def root_primes(h):
    fact = json.loads((HERE / 'factorized718.json').read_text(encoding='utf-8'))
    import sympy
    s = State([(7, E), (P, h)])
    out = []
    for q, c in fact[str(h)]['factors']:
        q = int(q)
        if q > 2 and q % 2 and s.D % q == 0 and sympy.isprime(q):
            out.append((q, min(c, 4)))
    return out


def graft(h, root_mode='factored+pool', use_pool=True):
    s = State([(7, E), (P, h)])
    roots = {q for q, c in root_primes(h)}
    adj = load_pool() if use_pool else {}
    if use_pool:
        vertices = set(map(int, adj))
        roots |= {q for q in vertices if q not in s.rows and q not in s.bad and s.D % q == 0}
    roots = sorted(q for q in roots if q not in s.rows and q not in s.bad)
    seen, edges = set(roots), []
    if use_pool:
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
    return s, roots, edges


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    hs = [int(x) for x in sys.argv[1:]] or [2, 8, 12]
    for h in hs:
        t0 = time.time()
        s, roots, edges = graft(h)
        print('h=%d base_bits=%d roots=%d edges=%d graft_sec=%.1f' % (
            h, s.base.bit_length(), len(roots), len(edges), time.time() - t0), flush=True)
        for head in (1, 2, 3, 4, 6, 8, 16, 32, 64, 128):
            t1 = time.time()
            ff = FastForest(s, roots, [tuple(e) for e in edges], head)
            v, mark = ff.lower()
            print('   head=%3d bits=%5d floor=%4d >B=%s sec=%.1f' % (
                head, v.bit_length(), floor10(v), v > B, time.time() - t1), flush=True)
