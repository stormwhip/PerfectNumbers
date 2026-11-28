"""Diagnose the weakest branches of a transplanted forest (discovery only)."""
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
import sympy

T = 77192844961
HERE = Path(__file__).resolve().parent


def load():
    d = json.loads((HERE / 'union_edges.json').read_text())
    return ({int(k): v for k, v in d['parent'].items()}, set(d['roots']))


def build(f, parent, allroots):
    s = C.State([(7, 34), (T, f)])
    cand = (set(parent) | set(parent.values()) | allroots) - set(s.rows) - set(s.bad)
    roots = sorted(p for p in cand if s.D % p == 0)
    kids = {}
    for q, z in parent.items():
        kids.setdefault(z, []).append(q)
    seen = set(roots)
    order = []
    stack = list(roots)
    while stack:
        z = stack.pop()
        for q in kids.get(z, ()):
            if q in seen or q in s.rows or q in s.bad or s.D % q == 0:
                continue
            seen.add(q)
            order.append((q, z))
            stack.append(q)
    return s, roots, order


def branches(F, z, h, maxf=None):
    """All branch values (top 2) at node z with required exponent h."""
    U2 = F.U2[z]
    out = []
    for sp in (False, True):
        if sp and (F.s.fixed_euler or z % 4 != 1 or gcd(z + 1, prod(F.s.bad)) > 1):
            continue
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        cnt = 0
        while f <= 4000:
            if z ** f >= B + 1:
                break
            size = z ** f
            S = sigma(z, f) // (2 if sp else 1)
            Cv = S
            while (g := gcd(Cv, F.U)) > 1:
                Cv //= g
            live = gcd(S, U2)
            value = size * Cv
            ch = []
            for q in F.kids[z]:
                if live > 1 and live % q == 0:
                    a = val(S, q)
                    full = F.node(q, a, 0)
                    value *= full
                    ch.append((q, a, len(str(full)) - 1))
            out.append((len(str(value)) - 1, z, f, int(sp),
                        len(str(Cv)) - 1, ch))
            f += step
            cnt += 1
            if cnt > 430:
                break
    out.sort()
    return out


def main(f):
    parent, allroots = load()
    s, roots, order = build(f, parent, allroots)
    F = C.Forest(s, roots, order, 460, record=True)
    v, mark = F.lower()
    print('f', f, 'bound10', len(str(v)) - 1, 'mark', mark)
    print('base10', len(str(F.base)) - 1)
    for z in roots:
        h = F.c[z]
        bs = branches(F, z, h)
        print('root', z, 'h', h, 'kids', len(F.kids[z]))
        for row in bs[:4]:
            print('   ', row)


if __name__ == '__main__':
    main(int(sys.argv[1]))
