"""Transplant the harvested graph, then greedy-grow by factoring witness emissions."""
from functools import lru_cache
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


@lru_cache(maxsize=200000)
def factor_sigma_cached(z, e, budget=1.5):
    """Partial odd-part factorization of sigma(z,e): list of distinct primes."""
    M = sigma(z, e)
    while M % 2 == 0:
        M //= 2
    out = []
    for p in sympy.primerange(3, 500):
        if p > M:
            break
        if M % p == 0:
            out.append(int(p))
            while M % p == 0:
                M //= p
    if M == 1:
        return tuple(out)
    if M.bit_length() <= 160:
        for p in sympy.factorint(M):
            if p > 2:
                out.append(int(p))
        return tuple(out)
    t0 = time.time()
    todo = [M]
    while todo and time.time() - t0 < budget:
        n = todo.pop(0)
        if n == 1 or sympy.isprime(n):
            if n > 1 and n not in out:
                out.append(int(n))
            continue
        g = None
        try:
            res = sympy.ntheory.factor_.ecm(n, B1=2000, B2=20000, max_curve=40)
            for f in res:
                if 1 < f < n:
                    g = int(f)
                    break
        except Exception:
            g = None
        if g is None:
            continue
        for part in (g, n // g):
            if part == 1:
                continue
            if sympy.isprime(part):
                if part not in out:
                    out.append(int(part))
            elif part.bit_length() <= 140:
                todo.append(part)
    return tuple(out)


def load():
    d = json.loads((HERE / 'union_edges.json').read_text())
    return ({int(k): v for k, v in d['parent'].items()}, set(d['roots']))


def build(f, parent, allroots, head):
    s = C.State([(7, 34), (T, f)])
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
            if q in seen or q in s.rows or q in s.bad or s.D % q == 0:
                continue
            seen.add(q)
            order.append((q, z))
            stack.append(q)
    return s, roots, order


class Hybrid:
    def __init__(self, f, head=460):
        self.f = f
        self.head = head
        self.parent, self.allroots = load()
        self.s, self.roots, self.order = build(f, self.parent, self.allroots, head)
        self.own = dict(self.order)          # q -> parent
        self.tried = set()                   # (z,e) emissions already factored

    def score(self):
        self.F = C.Forest(self.s, self.roots, sorted(self.own.items()),
                          self.head, record=True)
        v, mark = self.F.lower()
        return v, mark

    def add(self, q, z):
        if q < 3 or q in (7, T):
            return False
        if q in self.s.rows or q in self.s.bad or q in self.own:
            return False
        if self.s.D % q == 0:
            return False
        if not sympy.isprime(q):
            return False
        self.own[q] = z
        return True

    def step(self, max_emissions=40):
        v, mark = self.score()
        wit = list(self.F.witness(mark))
        added = 0
        done = 0
        for (z, f, Cv) in wit:
            if Cv <= 1:
                continue
            if (z, f) in self.tried:
                continue
            self.tried.add((z, f))
            done += 1
            for q in factor_sigma_cached(z, f):
                if self.add(q, z):
                    added += 1
            if done >= max_emissions:
                break
        return v, added, done

    def run(self, rounds=40, verbose=True):
        best = 0
        for it in range(rounds):
            t0 = time.time()
            v, added, done = self.step()
            best = max(best, v)
            if verbose:
                print('  r%02d bound10 %5d own %5d new %3d emis %2d %.1fs'
                      % (it, len(str(v)) - 1, len(self.own), added, done,
                         time.time() - t0), flush=True)
            if v > B:
                return v
            if added == 0:
                break
        return best


if __name__ == '__main__':
    for f in [int(a) for a in sys.argv[1:]] or [78]:
        h = Hybrid(f)
        print('f', f, 'roots', h.roots, 'start owners', len(h.own),
              'base10', len(str(h.s.X * h.s.D)) - 1, flush=True)
        v = h.run()
        print('FINAL f', f, 'bound10', len(str(v)) - 1, 'owners', len(h.own),
              flush=True)
