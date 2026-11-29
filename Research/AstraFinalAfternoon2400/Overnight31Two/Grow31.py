"""Discovery-only forest grower for one root-31 exact first fiber.

Harvested union ownership graph (BFS seed) + modular membership scan of the
certified prime pool + Ochem bank factorisation of fresh emissions, with the
optimal-witness repair loop of the root-34 worker.  Discovery only: acceptance is
ForestVerify.py / Audit/Check31Forest.py replaying the sealed packet.
"""
import json
import sys
import time
from math import gcd, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126'), str(HERE)]
from PivotCheck import C, exact_leaf  # noqa: E402
from FastForest import FastForest, sigma, sigma_odd, valuation  # noqa: E402
import sympy

B = 10 ** 2400
CERT_CAP = 2 ** 64
SMALL = tuple(sympy.primerange(2, 10 ** 6))

PARENT = None
KIDS = None
POOL = None
CERT = None


def load():
    global PARENT, KIDS, POOL, CERT, BANK
    if PARENT is not None:
        return
    d = json.loads((HERE / 'union_graph.json').read_text())
    PARENT = {int(k): v for k, v in d['parent'].items()}
    KIDS = {}
    for q, z in PARENT.items():
        KIDS.setdefault(z, []).append(q)
    POOL = [int(x) for x in (HERE / 'pool.txt').read_text().split()]
    POOL.sort()
    keys = {int(x) for x in (HERE / 'ecpp_keys.txt').read_text().split()}
    CERT = keys
    import BankBuild
    BankBuild.BANK = BankBuild.Bank()
    BANK = BankBuild.BANK


BANK = None
ORACLE = False


def cert(q):
    if ORACLE:
        return q > 2 and sympy.isprime(q)
    if q < CERT_CAP:
        return sympy.isprime(q)
    return q in CERT


DIVC = {}
FAC = {}


def divisors(z, f):
    key = (z, f)
    got = DIVC.get(key)
    if got is not None:
        return got
    S = sigma_odd(z, f)
    Sbits = S.bit_length()
    if Sbits > 3000:
        DIVC[key] = tuple()
        return DIVC[key]
    out = []
    for q in POOL:
        if q < 3:
            continue
        if q.bit_length() > Sbits:
            break
        if S % q == 0:
            out.append(q)
    DIVC[key] = tuple(out)
    return DIVC[key]


def factor_emission(z, f):
    """Certified prime factors of sigma_odd(z,f), from the bank + own factoring."""
    key = (z, f)
    got = FAC.get(key)
    if got is not None:
        return got
    S = sigma_odd(z, f)
    if S.bit_length() > 20000:
        FAC[key] = tuple()
        return FAC[key]
    rem = S
    found = {}
    for x in BANK.query(f'{z} {f + 1}'):
        if x > 1 and rem % x == 0:
            c = 0
            while rem % x == 0:
                rem //= x
                c += 1
            if ORACLE and x < S and sympy.isprime(x):
                found[x] = found.get(x, 0) + c
            elif x < CERT_CAP:
                found[x] = found.get(x, 0) + c
    if rem > 1:
        bits = rem.bit_length()
        if bits <= 200:
            try:
                fac = sympy.factorint(rem)
            except Exception:
                fac = None
            if fac and prod(p ** e for p, e in fac.items()) == rem:
                for p, e in fac.items():
                    if ORACLE or p < CERT_CAP:
                        found[p] = found.get(p, 0) + e
                rem = 1
        elif ORACLE and sympy.isprime(rem):
            found[rem] = 1
            rem = 1
        else:
            for p in SMALL:
                if rem % p == 0:
                    c = 0
                    while rem % p == 0:
                        rem //= p
                        c += 1
                    found[p] = found.get(p, 0) + c
                if rem == 1:
                    break
        # bounded ECM to peel medium prime factors (< 2**64 are certifiable by MR)
        if rem > 1 and ORACLE is False:
            t0 = time.time()
            todo = [rem]
            while todo and time.time() - t0 < 6.0:
                n = todo.pop(0)
                if n == 1:
                    continue
                if sympy.isprime(n):
                    if n < CERT_CAP:
                        found[n] = found.get(n, 0) + 1
                    continue
                g = None
                try:
                    from sympy.ntheory import ecm as _ecm
                    res = _ecm(n, B1=30000, B2=300000, max_curve=80)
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
                        if part < CERT_CAP:
                            found[part] = found.get(part, 0) + 1
                        else:
                            found[part] = found.get(part, 0) + 1
                    elif part.bit_length() <= 400:
                        todo.append(part)
    FAC[key] = tuple(found)
    return FAC[key]


class Grow:
    def __init__(self, h, roots, head=64, verbose=True, maxtime=1800, start=None):
        load()
        self.h = h
        self.s = C.State([(31, 2), (331, h)])
        self.head = head
        self.verbose = verbose
        self.t0 = time.time()
        self.maxtime = maxtime
        banned = set(self.s.bad) | set(self.s.rows) | set(self.s.present)
        self.roots = sorted(z for z in roots if self.s.D % z == 0 and z not in banned)
        own = {}
        if start is not None:
            d = json.loads(Path(start).read_text())
            raw = {int(q): int(z) for q, z in d['owners']}
            kids = {}
            for q, z in raw.items():
                kids.setdefault(z, []).append(q)
            seen = set(self.roots)
            stack = list(self.roots)
            while stack:
                z = stack.pop()
                for q in kids.get(z, ()):
                    if q in seen or q in banned or self.s.D % q == 0:
                        continue
                    seen.add(q)
                    own[q] = z
                    stack.append(q)
        else:
            seen = set(self.roots)
            stack = list(self.roots)
            while stack:
                z = stack.pop()
                for q in KIDS.get(z, ()):
                    if q in seen or q in banned or self.s.D % q == 0:
                        continue
                    seen.add(q)
                    own[q] = z
                    stack.append(q)
        self.own = own
        self.ff = FastForest(self.s, self.roots, sorted(own.items()), head, record=True)
        self.best_v = 0
        self.best_own = dict(own)
        self.witnodes = set()

    def safe(self, q):
        if q < 3:
            return False
        if q in self.s.rows or q in self.s.bad or q in self.roots:
            return False
        return self.s.D % q != 0

    def step(self):
        ff = self.ff
        v, mark = ff.lower()
        if v > self.best_v:
            self.best_v = v
            self.best_own = dict(ff.owners)
        wit = list(ff.witness(mark))
        wnodes = {z for (z, f, Cv) in wit}
        added = moved = 0
        for (z, f, Cv) in wit:
            if z in self.s.rows or z in self.s.bad:
                continue
            for q in divisors(z, f):
                if not self.safe(q) or not cert(q):
                    continue
                old = ff.owners.get(q)
                if old == z:
                    continue
                if old is not None and q in wnodes:
                    continue
                if old is None:
                    ff.add_owner(q, z)
                    added += 1
                else:
                    if ff.move_owner(q, z):
                        moved += 1
            if Cv > 1:
                for q in factor_emission(z, f):
                    if not self.safe(q) or not cert(q):
                        continue
                    if q in ff.owners:
                        continue
                    ff.add_owner(q, z)
                    added += 1
        return v, added, moved, len(wit)

    def run(self, goal=10 ** 2400, rounds=2000, same_limit=300):
        same = 0
        v = 0
        for it in range(rounds):
            t = time.time()
            v, added, moved, nwit = self.step()
            if self.verbose:
                print('  r%03d h%4d bound10 %5d own %5d +%d mv%d wit%3d %.2fs'
                      % (it, self.h, len(str(v)) - 1, len(self.ff.owners),
                         added, moved, nwit, time.time() - t), flush=True)
            if v > goal:
                return v
            if time.time() - self.t0 > self.maxtime:
                break
            if added == 0 and moved == 0:
                break
            if v == self.best_v:
                same += 1
                if same > same_limit:
                    break
            else:
                same = 0
        return self.best_v


ROOTS = {
    4: [3, 5, 37861, 63601],
    6: [3, 2180921, 604842197],
    130: [3, 263, 5503, 77291],
    150: [3, 20112810879947, 2204509363082628799],
    172: [3, 9343, 25951, 3152071073],
    178: [3, 359, 1797877, 3972766097],
    192: [3],
    222: [3, 80623421],
    240: [3, 30849553487],
    250: [3, 1489938511, 39851392489],
    280: [3, 341895312739, 72048099209171],
    282: [3, 1830611537],
}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('h', type=int)
    ap.add_argument('--head', type=int, default=64)
    ap.add_argument('--maxtime', type=float, default=1800)
    ap.add_argument('--oracle', action='store_true')
    ap.add_argument('--start', default=None)
    ap.add_argument('--same-limit', type=int, default=300)
    a = ap.parse_args()
    global ORACLE
    ORACLE = a.oracle
    g = Grow(a.h, ROOTS[a.h], head=a.head, maxtime=a.maxtime, start=a.start)
    print('h', a.h, 'roots', g.roots, 'seed own', len(g.own),
          'base10', len(str(g.s.X * g.s.D)) - 1, flush=True)
    v = g.run(same_limit=a.same_limit)
    print('FINAL h', a.h, 'bound10', len(str(v)) - 1,
          'best10', len(str(g.best_v)) - 1, 'own', len(g.ff.owners),
          'OK' if g.best_v > B else 'SHORT', flush=True)
    out = HERE / 'Work'
    out.mkdir(exist_ok=True)
    (out / f'best_{a.h}.json').write_text(json.dumps(
        {'h': a.h, 'head': g.head, 'roots': g.roots,
         'owners': sorted(g.best_own.items()),
         'digits': len(str(g.best_v)) - 1}, separators=(',', ':')))


if __name__ == '__main__':
    main()
