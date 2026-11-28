import sys
sys.setrecursionlimit(300000)
"""Fast discovery driver for the 21 residual (7,34) first exponents.

Builds an ownership forest from the harvested union graph and repairs the
optimal witness iteratively using candidate primes that provably divide each
emission (modular membership scan; no hard factorisation).  Discovery only.
"""
from math import gcd, prod
import json
import sys
import time
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'Session20261126'), str(R / 'Night2400/A'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from PivotCheck import C, B
from FastForest import FastForest, sigma, sigma_odd, valuation
import sympy

T = 77192844961
FIXED = (29, 2801, 4733, 2127431041)
HERE = Path(__file__).resolve().parent

PARENT = None
ROOTSET = None
NODES = None
DIVCACHE = {}
FAC = {}
ORACLE = {}
ORACLE_PATH = None
BADPRIMES = set()


def load_badprimes():
    global BADPRIMES
    p = HERE / 'Work' / 'badprimes.json'
    if p.exists():
        BADPRIMES = set(int(x) for x in json.loads(p.read_text()))


def oracle_load():
    global ORACLE_PATH
    ORACLE_PATH = HERE / 'Work' / 'factor_cache.json'
    if ORACLE_PATH.exists():
        raw = json.loads(ORACLE_PATH.read_text())
        for k, v in raw.items():
            ORACLE[k] = tuple(int(q) for q in v)


def oracle_save():
    if ORACLE_PATH is None:
        return
    ORACLE_PATH.write_text(json.dumps(
        {k: list(v) for k, v in ORACLE.items()}, separators=(',', ':')))


def factor_emission(z, f, budget=20.0):
    key = f'{z},{f}'
    got = ORACLE.get(key)
    if got is not None:
        return got
    from FactorOracle import factor_partial
    res = tuple(factor_partial(sigma_odd(z, f), budget))
    ORACLE[key] = res
    return res


def load():
    global PARENT, ROOTSET, NODES
    if PARENT is not None:
        return
    oracle_load()
    load_badprimes()
    d = json.loads((HERE / 'union_edges.json').read_text())
    PARENT = {int(k): v for k, v in d['parent'].items()}
    ROOTSET = set(d['roots']) | set(FIXED)
    nodes = set(PARENT) | set(PARENT.values()) | ROOTSET
    p2 = HERE / 'union_edges2.json'
    if p2.exists():
        d2 = json.loads(p2.read_text())
        nodes |= set(int(x) for x in d2.get('nodes', ()))
        ROOTSET |= set(int(x) for x in d2.get('roots', ())) | set(FIXED)
    NODES = sorted(nodes)


def divisors(z, f):
    key = (z, f)
    got = DIVCACHE.get(key)
    if got is not None:
        return got
    S = sigma_odd(z, f)
    lim = S.bit_length()
    out = []
    for q in NODES:
        if q == z or q.bit_length() > lim:
            continue
        if S % q == 0:
            out.append(q)
    DIVCACHE[key] = tuple(out)
    return tuple(out)


class Grow:
    def __init__(self, f, head=16, verbose=True, start=None):
        load()
        self.f = f
        self.head = head
        self.verbose = verbose
        self.s = C.State([(7, 34), (T, f)])
        s = self.s
        cand = (set(PARENT) | set(PARENT.values()) | ROOTSET) - set(s.rows) - set(s.bad)
        roots = set(p for p in cand if s.D % p == 0 and p not in BADPRIMES)
        # small compelled primes not present in the harvested pool
        D = s.D
        for p in sympy.primerange(3, 2_000_000):
            if p in s.rows or p in s.bad or p in BADPRIMES:
                continue
            if D % p == 0:
                roots.add(p)
        # medium compelled primes found by RootBank discovery
        rb = HERE / 'Work' / 'root_bank.json'
        if rb.exists():
            bank = json.loads(rb.read_text())
            for p in bank.get(str(f), {}):
                p = int(p)
                if p not in s.rows and p not in s.bad and p not in BADPRIMES \
                        and D % p == 0:
                    roots.add(p)
        self.roots = sorted(roots)
        own = {}
        if start is not None:
            d = json.loads(Path(start).read_text())
            raw_own = {int(q): int(z) for q, z in d['owners']}
            raw_own = {q: z for q, z in raw_own.items()
                       if q not in s.rows and q not in s.bad and q not in BADPRIMES
                       and s.D % q and q not in self.roots}
            kids = {}
            for q, z in raw_own.items():
                kids.setdefault(z, []).append(q)
            seen = set(self.roots)
            stack = list(self.roots)
            while stack:
                z = stack.pop()
                for q in kids.get(z, ()):
                    if q in seen or q in s.rows or q in s.bad or s.D % q == 0:
                        continue
                    seen.add(q)
                    own[q] = z
                    stack.append(q)
        else:
            kids = {}
            for q, z in PARENT.items():
                kids.setdefault(z, []).append(q)
            valid = set(self.roots)
            stack = list(self.roots)
            while stack:
                z = stack.pop()
                for q in kids.get(z, ()):
                    if q in valid or q in s.rows or q in s.bad or s.D % q == 0:
                        continue
                    valid.add(q)
                    own[q] = z
                    stack.append(q)
        self.own = own
        self.ff = FastForest(s, self.roots, sorted(own.items()), head, record=True)
        self.tried = set()
        self.best_v = 0
        self.best_own = dict(own)
        import os
        import random
        self.rng = (random.Random(int(os.environ['PS_SEED']))
                    if os.environ.get('PS_SEED') else None)

    def safe_divisor(self, q):
        s = self.s
        if q < 3 or q in (7, T) or q in BADPRIMES:
            return False
        if q in s.rows or q in s.bad or q in self.roots:
            return False
        return s.D % q != 0

    def step(self):
        v, mark = self.ff.lower()
        if v > self.best_v:
            self.best_v = v
            self.best_own = dict(self.ff.owners)
        wit = list(self.ff.witness(mark))
        if self.rng is not None:
            self.rng.shuffle(wit)
        active = set()
        for (z, f, Cv) in wit:
            S = sigma_odd(z, f)
            for q in self.ff.kids[z]:
                if S % q == 0:
                    active.add((q, z))
        added = moved = 0
        wnodes = {z for (z, f, Cv) in wit}
        for (z, f, Cv) in wit:
            for q in divisors(z, f):
                if not self.safe_divisor(q):
                    continue
                old = self.ff.owners.get(q)
                if old == z:
                    continue
                if old is not None and q in wnodes:
                    continue          # q carries current optimum: leave it
                if old is None:
                    self.ff.add_owner(q, z)
                    added += 1
                else:
                    if self.ff.move_owner(q, z):
                        moved += 1
            if Cv > 1:
                for q in factor_emission(z, f):
                    if q < 3 or not self.safe_divisor(q):
                        continue
                    if q in self.ff.owners:
                        continue
                    if not sympy.isprime(q):
                        continue
                    self.ff.add_owner(q, z)
                    added += 1
        return v, added, moved, len(wit)

    def run(self, rounds=300, target=None):
        goal = B if target is None else target
        v = 0
        same = 0
        for it in range(rounds):
            t0 = time.time()
            v, added, moved, nwit = self.step()
            if self.verbose:
                print('  r%03d f%2d bound10 %5d own %5d +%d mv%d wit%3d %.2fs'
                      % (it, self.f, len(str(v)) - 1, len(self.ff.owners),
                         added, moved, nwit, time.time() - t0), flush=True)
            if v >= goal:
                oracle_save()
                return v
            if added == 0 and moved == 0:
                break
            if v == self.best_v:
                same += 1
                if same > 30:
                    break
            else:
                same = 0
        oracle_save()
        return self.best_v


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('fibers', nargs='+', type=int)
    ap.add_argument('--head', type=int, default=16)
    ap.add_argument('--rounds', type=int, default=300)
    ap.add_argument('--out', type=Path)
    ap.add_argument('--start', type=Path)
    ap.add_argument('--goal', type=int, default=2400,
                    help='stop when floor(log10 bound) reaches this')
    a = ap.parse_args()
    for f in a.fibers:
        g = Grow(f, a.head, start=a.start)
        print('f', f, 'roots', g.roots, 'own', len(g.own),
              'base10', len(str(g.s.X * g.s.D)) - 1, flush=True)
        v = g.run(a.rounds, target=10 ** a.goal)
        print('FINAL f', f, 'bound10', len(str(v)) - 1,
              'best10', len(str(g.best_v)) - 1, 'own', len(g.ff.owners),
              'OK' if g.best_v > B else 'SHORT', flush=True)
        if a.out:
            out = a.out / f'best_{f}.json'
            out.write_text(json.dumps(
                {'f': f, 'head': a.head, 'roots': g.roots,
                 'owners': sorted(g.best_own.items())}, separators=(',', ':')))
            print('wrote', out, flush=True)


if __name__ == '__main__':
    main()

