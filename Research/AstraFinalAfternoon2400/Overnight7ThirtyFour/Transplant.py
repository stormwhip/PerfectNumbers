"""Transplant + head sweep: discovery scoring of the harvested ownership graph."""
from math import gcd, prod
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation')]
from PivotCheck import C, B
from Propagation import sigma, val

T = 77192844961
HERE = Path(__file__).resolve().parent


def load_edges():
    d = json.loads((HERE / 'union_edges.json').read_text())
    return ({int(k): v for k, v in d['parent'].items()},
            set(d['roots']))


def state(f):
    return C.State([(7, 34), (T, f)])


def build(f, parent, allroots, verbose=True):
    s = state(f)
    candidates = (set(parent) | set(parent.values()) | allroots) - set(s.rows) - set(s.bad)
    roots = sorted(p for p in candidates if s.D % p == 0)
    kids = {}
    for q, z in parent.items():
        kids.setdefault(z, []).append(q)
    seen = set(roots)
    order = []
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in kids.get(z, ()):
            if q in seen or q in s.rows or q in s.bad:
                continue
            if s.D % q == 0:
                continue
            seen.add(q)
            order.append((q, z))
            stack.append(q)
    return s, roots, order


def score(f, parent, allroots, head=460, verbose=True):
    s, roots, order = build(f, parent, allroots)
    t0 = time.time()
    F = C.Forest(s, roots, order, head, record=True)
    v, mark = F.lower()
    if verbose:
        print('f', f, 'head', head, 'roots', len(roots), 'owners', len(order),
              'base10', len(str(s.X * s.D)) - 1, 'bound10', len(str(v)) - 1,
              '%.1fs' % (time.time() - t0), flush=True)
    return s, roots, order, F, v


if __name__ == '__main__':
    parent, allroots = load_edges()
    targets = [int(a) for a in sys.argv[1:]] or [78]
    for f in targets:
        for head in (460, 200, 100, 64, 1000):
            score(f, parent, allroots, head)
