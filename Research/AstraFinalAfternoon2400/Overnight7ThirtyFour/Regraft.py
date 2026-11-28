"""Regraft v2: transplant harvested ownership, then grow witness emissions.

Improvements over v1: bounded head, best-so-far snapshot/restore, and a safe
re-parenting rule (never detach a prime that is active on the current optimal
witness) so the DP minimum cannot be silently weakened.  Discovery only.
"""
from functools import lru_cache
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
SMALL_PRIMES = list(sympy.primerange(3, 3000))


@lru_cache(maxsize=1000000)
def factor_sigma_cached(z, e, budget=1.2):
    M = sigma(z, e)
    while M % 2 == 0:
        M //= 2
    out = []
    for p in SMALL_PRIMES:
        if p > M:
            break
        if M % p == 0:
            out.append(int(p))
            while M % p == 0:
                M //= p
    if M == 1:
        return tuple(out)
    if M.bit_length() <= 200:
        try:
            for p in sympy.factorint(M):
                if p > 2:
                    out.append(int(p))
        except Exception:
            pass
        return tuple(out)
    t0 = time.time()
    todo = [M]
    while todo and time.time() - t0 < budget:
        n = todo.pop(0)
        if n == 1:
            continue
        if sympy.isprime(n):
            if n not in out:
                out.append(int(n))
            continue
        g = None
        try:
            res = sympy.ntheory.factor_.ecm(n, B1=3000, B2=30000, max_curve=50)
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
            elif part.bit_length() <= 120:
                todo.append(part)
    return tuple(out)


def load():
    d = json.loads((HERE / 'union_edges.json').read_text())
    return ({int(k): v for k, v in d['parent'].items()}, set(d['roots']))


class Regraft:
    def __init__(self, f, head=64):
        self.f = f
        self.head = head
        self.parent_hint, self.allroots = load()
        self.s = C.State([(7, 34), (T, f)])
        s = self.s
        cand = (set(self.parent_hint) | set(self.parent_hint.values())
                | self.allroots) - set(s.rows) - set(s.bad)
        self.roots = sorted(p for p in cand if s.D % p == 0)
        self.own = {}
        self._transplant()
        self.tried = set()
        self.best_v = 0
        self.best_own = dict(self.own)

    def _transplant(self):
        s = self.s
        kids = {}
        for q, z in self.parent_hint.items():
            kids.setdefault(z, []).append(q)
        valid = set(self.roots)
        stack = list(self.roots)
        while stack:
            z = stack.pop()
            for q in kids.get(z, ()):
                if q in valid or q in s.rows or q in s.bad or s.D % q == 0:
                    continue
                valid.add(q)
                self.own[q] = z
                stack.append(q)

    def score(self):
        self.F = C.Forest(self.s, self.roots, sorted(self.own.items()),
                          self.head, record=True)
        v, mark = self.F.lower()
        return v, mark

    def _ancestors(self, z):
        seen = set()
        while z in self.own:
            z = self.own[z]
            if z in seen:
                break
            seen.add(z)
        return seen

    def step(self):
        v, mark = self.score()
        if v > self.best_v:
            self.best_v = v
            self.best_own = dict(self.own)
        wit = list(self.F.witness(mark))
        # active edges on the witness: (child, parent)
        active = set()
        for (z, f, Cv) in wit:
            S = sigma(z, f)
            for q in self.F.kids[z]:
                if S % q == 0:
                    active.add((q, z))
        added = moved = 0
        for (z, f, Cv) in wit:
            if (z, f) in self.tried:
                continue
            self.tried.add((z, f))
            for q in factor_sigma_cached(z, f):
                if q < 3 or q == 7 or q == T or q == z:
                    continue
                if q in self.s.rows or q in self.s.bad or q in self.roots:
                    continue
                if self.s.D % q == 0:
                    continue
                old = self.own.get(q)
                if old == z:
                    continue
                if old is not None and (q, old) in active:
                    continue      # unsafe: q carries old parent's optimum
                if old is not None and q in self._ancestors(z):
                    continue      # cycle
                if not sympy.isprime(q):
                    continue
                self.own[q] = z
                if old is None:
                    added += 1
                else:
                    moved += 1
        return v, added, moved, len(wit)

    def run(self, rounds=80, verbose=True):
        v = 0
        for it in range(rounds):
            t0 = time.time()
            v, added, moved, nwit = self.step()
            if verbose:
                print('  r%02d bound10 %5d own %5d +%d mv%d wit%3d %.1fs'
                      % (it, len(str(v)) - 1, len(self.own), added, moved, nwit,
                         time.time() - t0), flush=True)
            if v > B:
                return v
            if added == 0 and moved == 0:
                break
        return self.best_v


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('fibers', nargs='+', type=int)
    ap.add_argument('--head', type=int, default=64)
    a = ap.parse_args()
    for f in a.fibers:
        h = Regraft(f, a.head)
        print('f', f, 'head', a.head, 'roots', h.roots, 'start own', len(h.own),
              'base10', len(str(h.s.X * h.s.D)) - 1, flush=True)
        v = h.run()
        print('FINAL f', f, 'bound10', len(str(v)) - 1, 'own', len(h.own),
              'best10', len(str(h.best_v)) - 1,
              'OK' if h.best_v > B else 'SHORT', flush=True)
