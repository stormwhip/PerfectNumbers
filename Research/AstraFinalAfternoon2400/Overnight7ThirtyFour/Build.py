"""Discovery greedy forest builder for canonical (7,34) residual firsts.

Iteratively: score current owner graph with Compose.Forest, walk the optimal
witness, factor the sigma emissions on that witness, attach newly found prime
factors as children, repeat.  Discovery only; acceptance is a separate replay.
"""
from functools import lru_cache
from math import gcd, prod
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
P = [(7, 34)]
FIXED = [2127431041, 2801, 4733, 29]   # always divide sigma(7^34), never in X


def odd(n):
    return n >> (n & -n).bit_length() - 1 if n else 0


def state(rows):
    s = C.State([tuple(r) for r in rows])
    return s


def factor_sigma(z, e, budget=2.0, max_bits=70):
    """Partial factorization of sigma(z,e)/2^v: return list of certified-look primes."""
    M = sigma(z, e)
    while M % 2 == 0:
        M //= 2
    if M == 1:
        return []
    out = []
    # always trial divide a modest set of small primes
    for p in sympy.primerange(3, 2000):
        if p > M:
            break
        if M % p == 0:
            out.append(int(p))
            while M % p == 0:
                M //= p
    if M == 1:
        return out
    if M.bit_length() <= 200:
        for p in sympy.factorint(M):
            if p > 2:
                out.append(int(p))
        return out
    # bounded ECM to peel factors of at most max_bits
    t0 = time.time()
    todo = [M]
    while todo and time.time() - t0 < budget:
        n = todo.pop(0)
        if n == 1 or sympy.isprime(n):
            continue
        g = None
        try:
            res = sympy.ntheory.factor_.ecm(n, B1=2000, B2=10000, max_curve=40)
            for f in res:
                if 1 < f < n:
                    g = f
                    break
        except Exception:
            g = None
        if g is None:
            continue
        for part in (g, n // g):
            if part == 1:
                continue
            if sympy.isprime(part):
                if part.bit_length() <= max_bits:
                    out.append(int(part))
            elif part.bit_length() <= 160:
                todo.append(part)
    return out


class Build:
    def __init__(self, f, head=460, limit=10 ** 7, verbose=True):
        self.f = f
        self.head = head
        self.verbose = verbose
        self.rows = [(7, 34), (T, f)]
        self.s = C.State(self.rows)
        X, S, D = self.s.X, self.s.S, self.s.D
        # small prime factors of D by trial division
        rem = D
        small = {}
        for p in sympy.primerange(3, limit + 1):
            if p > rem:
                break
            if rem % p == 0:
                e = 0
                while rem % p == 0:
                    rem //= p
                    e += 1
                small[p] = e
        assert all(D % p == 0 for p in small) and all(D % p == 0 for p in FIXED)
        # peel medium primes out of the remaining cofactor with bounded effort
        med = {}
        if rem > 1 and not sympy.isprime(rem):
            for p in self._medium(rem):
                if rem % p == 0:
                    med[p] = 0
                    while rem % p == 0:
                        rem //= p
                        med[p] += 1
        roots = sorted(set(small) | set(med) | set(FIXED))
        self.roots = roots
        self.owners = {}
        self.log = []

    @staticmethod
    def _medium(n, rounds=200, budget=3.0):
        t0 = time.time()
        todo = [n]
        found = []
        while todo and time.time() - t0 < budget:
            m = todo.pop()
            if m == 1 or sympy.isprime(m):
                if m > 1:
                    found.append(int(m))
                continue
            g = None
            try:
                r = sympy.ntheory.factor_.ecm(m, B1=5000, B2=50000, max_curve=60)
                for v in r:
                    if 1 < v < m:
                        g = int(v)
                        break
            except Exception:
                g = None
            if g is None:
                continue
            todo.extend((g, m // g))
        return found

    def score(self):
        self.F = C.Forest(self.s, self.roots, sorted(self.owners.items()),
                          self.head, record=True)
        v, mark = self.F.lower()
        return v, mark

    def step(self):
        v, mark = self.score()
        wit = list(self.F.witness(mark))
        added = 0
        for (z, f, Cv) in wit:
            if Cv <= 1:
                continue
            for q in factor_sigma(z, f):
                if q < 3 or q == 7 or q == T:
                    continue
                if q in self.s.rows or q in self.s.bad or q in self.roots:
                    continue
                if q in self.owners:
                    continue
                if self.s.D % q == 0:
                    continue
                self.owners[q] = z
                added += 1
        return v, added

    def run(self, rounds=60, target=None):
        tgt = target if target is not None else B
        best = 0
        for it in range(rounds):
            t0 = time.time()
            v, added = self.step()
            if v > best:
                best = v
            if self.verbose:
                print('  round %2d bound10 %5d owners %5d added %3d %.1fs'
                      % (it, len(str(v)) - 1, len(self.owners), added, time.time() - t0),
                      flush=True)
            if v > tgt:
                return v
            if added == 0:
                break
        return best


if __name__ == '__main__':
    f = int(sys.argv[1])
    b = Build(f)
    print('f', f, 'roots', b.roots, 'base10', len(str(b.s.X * b.s.D)) - 1, flush=True)
    v = b.run()
    print('final bound10', len(str(v)) - 1, 'owners', len(b.owners), flush=True)
