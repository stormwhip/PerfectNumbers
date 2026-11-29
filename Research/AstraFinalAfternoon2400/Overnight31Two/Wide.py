"""Discovery-only: wide bank-driven sigma tree, expanding several candidates per node.

For each node z with required exponent a the DP evaluates candidate exponents
f = a, a+2, ...; this builder expands the first FANOUT candidates of every node.
All owners are certified primes (< 2**64 or with a sealed ECPP chain).
"""
import json
import sys
import time
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402
import sympy

CERT_CAP = 2 ** 64
SMALL_PRIMES = tuple(sympy.primerange(2, 10 ** 6))


class Wide:
    def __init__(self, h, roots, cert_keys, bank, budget=15000, fanout=4, maxdepth=12):
        self.s = C.State([(31, 2), (331, h)])
        self.roots = tuple(sorted(z for z in roots if self.s.D % z == 0))
        self.cert_keys = cert_keys
        self.bank = bank
        self.budget = budget
        self.fanout = fanout
        self.maxdepth = maxdepth
        self.parent = {}
        self.have = set(self.roots)
        self.banned = set(BANNED) | set(dict(self.s.rows)) | set(self.s.present)
        self.t0 = time.time()
        self._sf = {}
        self.evals = 0
        self.valuations = {}
        self.attached = set()

    def cert(self, q):
        if q < CERT_CAP:
            return sympy.isprime(q)
        return q in self.cert_keys

    def valuation_sigma(self, z, f, q):
        key = (z, f, q)
        if key in self.valuations:
            return self.valuations[key]
        a = 0
        qq = q
        while a < 8 and pow(z, f + 1, qq) == 1 and (z - 1) % qq != 0:
            a += 1
            qq *= q
        self.valuations[key] = a
        return a

    def sigma_factors(self, z, f):
        key = (z, f)
        if key in self._sf:
            return self._sf[key]
        S = (pow(z, f + 1) - 1) // (z - 1)
        if f % 2:
            S //= 2
        found = {}
        rem = S
        for x in self.bank.query(f'{z} {f + 1}'):
            if x > 1 and rem % x == 0:
                cnt = 0
                while rem % x == 0:
                    rem //= x
                    cnt += 1
                found[x] = found.get(x, 0) + cnt
        if rem > 1:
            if rem.bit_length() <= 180:
                try:
                    f2 = sympy.factorint(rem)
                except Exception:
                    f2 = None
                if f2 and sympy.prod(p ** e for p, e in f2.items()) == rem:
                    for p, e in f2.items():
                        found[p] = found.get(p, 0) + e
                    rem = 1
            elif rem.bit_length() <= 4000:
                for p in SMALL_PRIMES:
                    if rem % p == 0:
                        cnt = 0
                        while rem % p == 0:
                            rem //= p
                            cnt += 1
                        found[p] = found.get(p, 0) + cnt
                    if rem == 1:
                        break
        out = []
        for q in found:
            if q in self.banned or q in self.s.rows or q in self.have:
                continue
            if self.s.D % q == 0 or (z - 1) % q == 0:
                continue
            if not self.cert(q):
                continue
            out.append(q)
        out.sort(reverse=True)
        self._sf[key] = out
        return out

    def evaluate(self, head):
        self.evals += 1
        F = C.Forest(self.s, list(self.roots), list(self.parent.items()), head, record=True)
        b, w = F.lower()
        return b, w, F

    def attach_subtree(self, z, a, depth):
        if depth > self.maxdepth or len(self.parent) >= self.budget:
            return
        f0 = a + (a % 2)
        for i in range(self.fanout):
            f = f0 + 2 * i
            for q in self.sigma_factors(z, f):
                if q in self.have:
                    continue
                self.parent[q] = z
                self.have.add(q)
                if len(self.parent) >= self.budget:
                    return
                self.attach_subtree(q, self.valuation_sigma(z, f, q), depth + 1)

    def run(self, heads=(16, 32, 64, 128, 256, 512), rounds=200, timelimit=3000):
        for root in self.roots:
            self.attach_subtree(root, valuation(self.s.D, root), 0)
        best = (0, None, None, None)
        for hd in heads:
            b, w, F = self.evaluate(hd)
            if b > best[0]:
                best = (b, hd, w, F)
        b, head, w, F = best
        print(f'  init digits {len(str(b)) - 1} nodes {len(self.parent)} bank {self.bank.calls} '
              f'head {head} t={round(time.time() - self.t0, 1)}', flush=True)
        for it in range(rounds):
            if b > B or time.time() - self.t0 > timelimit:
                break
            if w is None:
                break
            grew = False
            for (z, f, Cc) in F.witness(w):
                if z in self.s.rows or z in self.banned:
                    continue
                for q in self.sigma_factors(z, f):
                    if q in self.have:
                        continue
                    self.parent[q] = z
                    self.have.add(q)
                    self.attach_subtree(q, self.valuation_sigma(z, f, q), 1)
                    grew = True
                    if len(self.parent) >= self.budget:
                        break
                if grew:
                    break
            if not grew:
                break
            b, head, w, F = best
            for hd in heads:
                b2, w2, F2 = self.evaluate(hd)
                if b2 > b:
                    b, head, w, F = b2, hd, w2, F2
            print(f'  it {it} digits {len(str(b)) - 1} nodes {len(self.parent)} '
                  f'head {head} evals {self.evals} t={round(time.time() - self.t0, 1)}', flush=True)
        return b, head, b > B


if __name__ == '__main__':
    import argparse
    sys.path.insert(0, str(HERE))
    from BankBuild import Bank, load_cert_keys
    ap = argparse.ArgumentParser()
    ap.add_argument('h', type=int)
    ap.add_argument('roots')
    ap.add_argument('--budget', type=int, default=15000)
    ap.add_argument('--fanout', type=int, default=4)
    ap.add_argument('--depth', type=int, default=12)
    a = ap.parse_args()
    bank = Bank()
    keys = load_cert_keys()
    w = Wide(a.h, [int(x) for x in a.roots.split(',')], keys, bank,
             budget=a.budget, fanout=a.fanout, maxdepth=a.depth)
    import json as J
    val, head, closed = w.run()
    out = {'h': a.h, 'roots': list(w.roots), 'head': head,
           'owners': sorted([q, z] for q, z in w.parent.items()),
           'digits': len(str(val)) - 1, 'closed': closed}
    (HERE / f'wide_h{a.h}.json').write_text(J.dumps(out))
    print(J.dumps({'h': a.h, 'digits': len(str(val)) - 1, 'closed': closed,
                   'nodes': len(w.parent), 'head': head}))
    bank.close()
