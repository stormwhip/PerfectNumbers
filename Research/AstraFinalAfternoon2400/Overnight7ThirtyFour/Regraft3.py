"""Regraft v3: transplant harvested ownership, then repair weak branches using
candidate primes that provably divide the emission (membership scan, no hard
factorisation).  Discovery only; acceptance replays the sealed forest.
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


def load():
    d = json.loads((HERE / 'union_edges.json').read_text())
    parent = {int(k): v for k, v in d['parent'].items()}
    roots = set(d['roots'])
    nodes = set(parent) | set(parent.values()) | roots
    return parent, roots, nodes


def odd_part(M):
    while M % 2 == 0:
        M //= 2
    return M


class Regraft:
    def __init__(self, f, head=32, parent=None, roots_set=None, nodes_set=None):
        self.f = f
        self.head = head
        self.parent_hint = parent
        self.allroots = roots_set
        self.candidates = sorted(nodes_set)
        self.s = C.State([(7, 34), (T, f)])
        s = self.s
        cand = (set(self.parent_hint) | set(self.parent_hint.values())
                | self.allroots) - set(s.rows) - set(s.bad)
        self.roots = sorted(p for p in cand if s.D % p == 0)
        self.own = {}
        self._transplant()
        self.tried = set()
        self.divcache = {}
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

    def divisors(self, z, f):
        key = (z, f)
        if key in self.divcache:
            return self.divcache[key]
        S = sigma(z, f)
        if f % 2:
            S //= 2
        found = []
        for q in self.candidates:
            if q == z:
                continue
            if S % q == 0:
                found.append(q)
        self.divcache[key] = tuple(found)
        return tuple(found)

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
        active = set()
        for (z, f, Cv) in wit:
            S = sigma(z, f)
            for q in self.F.kids[z]:
                if S % q == 0:
                    active.add((q, z))
        added = moved = 0
        for (z, f, Cv) in wit:
            if Cv > 1:
                continue          # fresh mass already paid; no repair needed
            if (z, f) in self.tried:
                continue
            self.tried.add((z, f))
            for q in self.divisors(z, f):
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
                    continue
                if old is not None and q in self._ancestors(z):
                    continue
                if not sympy.isprime(q):
                    continue
                self.own[q] = z
                if old is None:
                    added += 1
                else:
                    moved += 1
        return v, added, moved, len(wit)

    def run(self, rounds=200, verbose=True):
        v = 0
        for it in range(rounds):
            t0 = time.time()
            v, added, moved, nwit = self.step()
            if verbose:
                print('  r%03d bound10 %5d own %5d +%d mv%d wit%3d %.1fs'
                      % (it, len(str(v)) - 1, len(self.own), added, moved, nwit,
                         time.time() - t0), flush=True)
            if v > B:
                return v
            if added == 0 and moved == 0:
                break
        return self.best_v


def run_one(f, head):
    parent, roots, nodes = load()
    h = Regraft(f, head, parent, roots, nodes)
    print('f', f, 'head', head, 'roots', h.roots, 'own', len(h.own),
          'base10', len(str(h.s.X * h.s.D)) - 1, flush=True)
    v = h.run()
    print('FINAL f', f, 'head', head, 'bound10', len(str(v)) - 1,
          'best10', len(str(h.best_v)) - 1, 'own', len(h.own),
          'OK' if h.best_v > B else 'SHORT', flush=True)
    return h


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('fibers', nargs='+', type=int)
    ap.add_argument('--head', type=int, default=32)
    ap.add_argument('--rounds', type=int, default=200)
    a = ap.parse_args()
    for f in a.fibers:
        run_one(f, a.head)
