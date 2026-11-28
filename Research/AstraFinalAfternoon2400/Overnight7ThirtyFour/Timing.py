"""Timing probe for one Regraft3 round on f=78: score cost and per-emission cost."""
from math import gcd
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
from Propagation import sigma, val
import sympy

T = 77192844961
HERE = Path(__file__).resolve().parent


def main(f=78, head=32):
    d = json.loads((HERE / 'union_edges.json').read_text())
    parent = {int(k): v for k, v in d['parent'].items()}
    roots_set = set(d['roots'])
    nodes = set(parent) | set(parent.values()) | roots_set
    s = C.State([(7, 34), (T, f)])
    cand = (set(parent) | set(parent.values()) | roots_set) - set(s.rows) - set(s.bad)
    roots = sorted(p for p in cand if s.D % p == 0)
    kids = {}
    for q, z in parent.items():
        kids.setdefault(z, []).append(q)
    own = {}
    valid = set(roots)
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in kids.get(z, ()):
            if q in valid or q in s.rows or q in s.bad or s.D % q == 0:
                continue
            valid.add(q)
            own[q] = z
            stack.append(q)
    print('roots', roots, 'own', len(own), flush=True)
    t0 = time.time()
    F = C.Forest(s, roots, sorted(own.items()), head, record=True)
    print('construct %.2fs' % (time.time() - t0), 'U bits', F.U.bit_length(), flush=True)
    t0 = time.time()
    v, mark = F.lower()
    print('lower %.2fs bound10 %d' % (time.time() - t0, len(str(v)) - 1), flush=True)
    t0 = time.time()
    wit = list(F.witness(mark))
    print('witness %.2fs nodes %d' % (time.time() - t0, len(wit)), flush=True)
    for (z, ff, Cv) in wit:
        t0 = time.time()
        S = sigma(z, ff)
        if ff % 2:
            S //= 2
        hits = 0
        for q in nodes:
            if q != z and S % q == 0:
                hits += 1
        print('  emis z bits %4d f %3d C10 %4d sigdig %4d hits %2d %.2fs'
              % (z.bit_length(), ff, len(str(Cv)) - 1, len(str(S)), hits,
                 time.time() - t0), flush=True)


if __name__ == '__main__':
    f = int(sys.argv[1]) if len(sys.argv) > 1 else 78
    hs = [int(x) for x in sys.argv[2:]] or [32]
    for h in hs:
        print('=== head', h, flush=True)
        main(f, h)
