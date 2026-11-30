"""Longer shared-composite ECM hunt for C_12 = Phi_13(T)/130027 and
C_18 = Phi_19(T)/19/42409.  Any prime factor found divides D in every cell of
that fibre and can be used as a new compelled root.

Discovery only; writes SharedEcm.json {f: {prime: bits}}.
"""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C
from PrimeCheck import prime64
from sympy.ntheory.ecm import _ecm_one_factor
from sympy import isprime, factorint

T, P, E = Lib.T, Lib.P, Lib.E
PIVOT = Lib.PIVOT
TWO64 = 2**64


def cf(f):
    s0 = C.State([(P, E), (T, f)])
    return s0.D // PIVOT[f]


def split(n, B1, B2, curves):
    try:
        g = _ecm_one_factor(n, B1=B1, B2=B2, max_curve=curves)
    except Exception:
        return None
    if g and 1 < g < n:
        return int(g)
    return None


def collect(n, budget, plans, out, tag):
    t0 = time.time()
    todo = [n]
    while todo and time.time() - t0 < budget:
        m = min(todo, key=lambda x: x.bit_length())
        todo.remove(m)
        if m == 1:
            continue
        if m < TWO64:
            if isprime(m):
                out[str(m)] = m.bit_length()
            else:
                for q in factorint(m):
                    q = int(q)
                    if q < TWO64 and isprime(q):
                        out[str(q)] = q.bit_length()
            continue
        got = False
        for (B1, B2, cv) in plans:
            if time.time() - t0 > budget:
                break
            g = split(m, B1, B2, cv)
            if g:
                print('  [%s] split %d-bit by %d-bit (B1=%d) t=%.0fs'
                      % (tag, m.bit_length(), g.bit_length(), B1,
                         time.time() - t0), flush=True)
                todo.extend([g, m // g])
                got = True
                break
        if not got:
            break   # give up on this cofactor
    return out


if __name__ == '__main__':
    which = sys.argv[1]
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else 240
    f = int(which)
    n = cf(f)
    print('C_%d bits=%d' % (f, n.bit_length()), flush=True)
    out = {}
    plans = [(1000, 10000, 60), (5000, 50000, 60), (20000, 200000, 40),
             (100000, 1000000, 20)]
    collect(n, budget, plans, out, 'C%d' % f)
    path = HERE / 'SharedEcm.json'
    old = json.loads(path.read_text()) if path.exists() else {}
    old[str(f)] = out
    path.write_text(json.dumps(old, indent=0))
    print('found', sorted((int(k), v) for k, v in out.items()), flush=True)
