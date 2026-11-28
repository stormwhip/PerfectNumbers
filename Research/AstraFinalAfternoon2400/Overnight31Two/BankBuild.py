"""Discovery-only sigma-chain forest builder driven by the Ochem factor bank (WSL).

The bank (facts.idx / facts.dat at /home/storm/opn) is keyed by "<p> <a+1>" and
lists prime factors of sigma(p^a) with powers of two removed.  Every child prime
kept here is either < 2**64 (deterministic MR) or carries a sealed ECPP chain
harvested from the repository, so the sealed forest is exactly replayable.
"""
import json
import subprocess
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
QBANK = '/mnt/e/PerfectNumbers/Research/AstraFinalAfternoon2400/Overnight31Two/qbank'
KEYFILE = HERE / 'ecpp_keys.txt'
SMALL_PRIMES = tuple(sympy.primerange(2, 10 ** 6))


class Bank:
    def __init__(self):
        self.p = subprocess.Popen(
            ['wsl', '-e', QBANK, '/home/storm/opn/'],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
        self.cache = {}
        self.calls = 0

    def query(self, key):
        if key in self.cache:
            return self.cache[key]
        self.calls += 1
        self.p.stdin.write((key + '\n').encode())
        self.p.stdin.flush()
        line = self.p.stdout.readline().decode().strip()
        factors = []
        if '=>' in line and not line.endswith('MISS'):
            body = line.split('=>', 1)[1].strip()
            factors = [int(x) for x in body.split()] if body else []
        self.cache[key] = factors
        return factors

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=5)
        except Exception:
            self.p.kill()


def load_cert_keys():
    return {int(x) for x in KEYFILE.read_text().split()}


class Builder:
    def __init__(self, h, roots, cert_keys, budget=4000, depth=9):
        self.s = C.State([(31, 2), (331, h)])
        self.roots = tuple(sorted(z for z in roots if self.s.D % z == 0))
        self.cert_keys = cert_keys
        self.budget = budget
        self.depth = depth
        self.parent = {}
        self.have = set(self.roots)
        self.banned = set(BANNED) | set(dict(self.s.rows)) | set(self.s.present)
        self.bank = BANK
        self.head = 256
        self.t0 = time.time()
        self.valuations = {}
        self._sf = {}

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
        """Prime divisors of sigma_odd(z,f) that are certifiable and usable."""
        key = (z, f)
        if key in self._sf:
            return self._sf[key]
        S = (pow(z, f + 1) - 1) // (z - 1)
        if f % 2:
            S //= 2
        facs = list(self.bank.query(f'{z} {f + 1}'))
        rem = S
        found = {}
        for x in facs:
            if x > 1 and rem % x == 0:
                cnt = 0
                while rem % x == 0:
                    rem //= x
                    cnt += 1
                found[x] = found.get(x, 0) + cnt
        if rem > 1:
            if rem.bit_length() <= 200:
                try:
                    f2 = sympy.factorint(rem)
                except Exception:
                    f2 = None
                if f2 and sympy.prod(p ** e for p, e in f2.items()) == rem:
                    for p, e in f2.items():
                        found[p] = found.get(p, 0) + e
                    rem = 1
            elif rem.bit_length() <= 1200:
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
            if q in self.have or q in self.banned or q in self.s.rows:
                continue
            if self.s.D % q == 0:
                continue
            if (z - 1) % q == 0:
                continue
            if not self.cert(q):
                continue
            out.append(q)
        out.sort(reverse=True)
        self._sf[key] = out
        return out

    def add(self, q, z):
        self.parent[q] = z
        self.have.add(q)

    def expand(self, z, a, depth=0):
        if depth > self.depth or len(self.parent) >= self.budget:
            return 0
        f = a + (a % 2)
        added = 0
        for q in self.sigma_factors(z, f):
            if q in self.have:
                continue
            self.add(q, z)
            added += 1
            if len(self.parent) >= self.budget:
                break
            aq = self.valuation_sigma(z, f, q)
            added += self.expand(q, aq, depth + 1)
            if len(self.parent) >= self.budget:
                break
        return added

    def expand_candidate(self, z, f, depth=0):
        if depth > self.depth or len(self.parent) >= self.budget:
            return 0
        added = 0
        for q in self.sigma_factors(z, f):
            if q in self.have:
                continue
            self.add(q, z)
            added += 1
            if len(self.parent) >= self.budget:
                break
            aq = self.valuation_sigma(z, f, q)
            added += self.expand(q, aq, depth + 1)
        return added

    def evaluate(self, head=None):
        hd = self.head if head is None else head
        F = C.Forest(self.s, list(self.roots), list(self.parent.items()), hd, record=True)
        b, w = F.lower()
        return b, w, F

    def run(self, rounds=300, timelimit=2400):
        for root in self.roots:
            self.expand(root, valuation(self.s.D, root))
        best = 0
        besthead = self.head
        for it in range(rounds):
            # try a few heads and keep the best
            local = (0, None, None, None)
            for hd in (32, 64, 128, 256, 512, 1024):
                b, w, F = self.evaluate(hd)
                if b > local[0]:
                    local = (b, hd, w, F)
            b, hd, w, F = local
            if b > best:
                best, besthead = b, hd
            print(f'  it {it} digits {len(str(b)) - 1} head {hd} nodes {len(self.parent)} '
                  f'bank {self.bank.calls} t={round(time.time() - self.t0, 1)}', flush=True)
            if b > B:
                return b, hd, True
            if w is None:
                break
            grew = False
            for (z, f, Cc) in F.witness(w):
                if z in self.s.rows or z in self.banned:
                    continue
                n0 = len(self.parent)
                self.expand_candidate(z, f)
                if len(self.parent) > n0:
                    grew = True
            if not grew:
                break
            if time.time() - self.t0 > timelimit:
                break
        return best, besthead, best > B


BANK = None
if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('h', type=int)
    ap.add_argument('roots')
    ap.add_argument('--budget', type=int, default=4000)
    ap.add_argument('--head', type=int, default=256)
    a = ap.parse_args()
    BANK = Bank()
    keys = load_cert_keys()
    b = Builder(a.h, [int(x) for x in a.roots.split(',')], keys, budget=a.budget)
    b.head = a.head
    val, head, closed = b.run()
    out = {'h': a.h, 'roots': list(b.roots), 'head': head,
           'owners': sorted([q, z] for q, z in b.parent.items()),
           'digits': len(str(val)) - 1, 'closed': closed}
    (HERE / f'bank_h{a.h}.json').write_text(json.dumps(out))
    print(json.dumps({'h': a.h, 'digits': len(str(val)) - 1, 'closed': closed,
                      'nodes': len(b.parent), 'head': head}))
    BANK.close()
