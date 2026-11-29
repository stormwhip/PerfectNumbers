"""Discovery-only: rebuild sigma-chain forests from the union of all preserved trees.

For a node z at required exponent a the DP checks the candidate exponent
f = a + a%2; any preserved edge (q,z) is kept only if q really divides
sigma_odd(z,f) for that f (one modular power test).  All such q are certified
primes with sealed ECPP chains.  Richness beyond a single preserved tree comes
from taking the union over all trees, per candidate.
"""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, sigma, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402
import sympy

SMALL = tuple(sympy.primerange(2, 10 ** 6))
CERT_CAP = 2 ** 64


def load():
    trees = json.loads((HERE / 'forest_harvest.json').read_text())
    kids = defaultdict(set)
    for t in trees:
        for q, z in t['owners']:
            kids[z].add(q)
    db = json.loads((HERE / 'ecpp_harvest.json').read_text())
    return kids, db


class Builder:
    def __init__(self, h, roots, budget=4000, depth=10):
        self.s = C.State([(31, 2), (331, h)])
        self.roots = tuple(sorted(z for z in roots if self.s.D % z == 0))
        self.budget = budget
        self.depth = depth
        self.parent = {}
        self.have = set(self.roots)
        self.banned = set(BANNED) | set(dict(self.s.rows)) | set(self.s.present)
        self.kids, self.db = KIDS, DB
        self.small_cache = {}
        self.t0 = time.time()
        self.head = 256

    def cert(self, q):
        return q < CERT_CAP or str(q) in self.db

    def trial_factors(self, S):
        key = S
        if key in self.small_cache:
            return self.small_cache[key]
        out = {}
        n = S
        for p in SMALL:
            if n % p == 0:
                e = 0
                while n % p == 0:
                    n //= p
                    e += 1
                out[p] = e
            if n == 1:
                break
        if n > 1 and n < CERT_CAP:
            out[n] = out.get(n, 0) + 1
            n = 1
        if n > 1 and n.bit_length() <= 128:
            try:
                f2 = sympy.factorint(n)
            except Exception:
                f2 = None
            if f2 and sympy.prod(p ** e for p, e in f2.items()) == n:
                for p, e in f2.items():
                    out[p] = out.get(p, 0) + e
                n = 1
        self.small_cache[key] = (out, n)
        return out, n

    def expand(self, z, a, depth):
        """Declare all certifiable prime divisors of sigma_odd(z,f) as children."""
        if depth > self.depth:
            return 0
        f = a + (a % 2)
        S = sigma(z, f)
        cand = set(self.kids.get(z, ()))
        smallf, cof = self.trial_factors(S)
        cand.update(smallf)
        added = 0
        # larger children first: their node values dominate the product
        for q in sorted(cand, reverse=True):
            if q in self.have or q in self.banned or q in self.s.rows:
                continue
            if self.s.D % q == 0:
                continue
            if not self.cert(q):
                continue
            if pow(z, f + 1, q) != 1:
                continue
            if (z - 1) % q == 0:
                continue
            aq = smallf.get(q)
            if aq is None:
                aq = 1
                if pow(z, f + 1, q * q) == 1 and (z - 1) % (q * q) != 0:
                    aq = 2
            self.parent[q] = z
            self.have.add(q)
            added += 1
            if len(self.parent) >= self.budget:
                break
            added += self.expand(q, aq, depth + 1)
            if len(self.parent) >= self.budget:
                break
        return added

    def evaluate(self):
        F = C.Forest(self.s, list(self.roots), list(self.parent.items()), self.head, record=True)
        b, w = F.lower()
        return b, w, F

    def run(self):
        # phase 1: expand the binding candidate of every root and descendant
        for root in self.roots:
            v = valuation(self.s.D, root)
            self.expand(root, v, 0)
        best = 0
        for it in range(200):
            b, w, F = self.evaluate()
            print(f'  it {it} digits {len(str(b)) - 1} nodes {len(self.parent)} t={round(time.time() - self.t0, 1)}', flush=True)
            if b > best:
                best = b
            if b > B:
                return b, True
            if w is None:
                break
            grew = False
            for (z, f, Cc) in F.witness(w):
                if z in self.s.rows or z in self.banned:
                    continue
                n0 = len(self.parent)
                # expand this exact candidate exponent f
                self.expand_candidate(z, f, 1)
                if len(self.parent) > n0:
                    grew = True
            if not grew:
                break
        b, w, F = self.evaluate()
        return b, b > B

    def expand_candidate(self, z, f, depth):
        """Like expand() but for an explicit candidate f (used when witness shows it)."""
        if depth > self.depth:
            return 0
        S = sigma(z, f)
        cand = set(self.kids.get(z, ()))
        smallf, cof = self.trial_factors(S)
        cand.update(smallf)
        added = 0
        for q in sorted(cand, reverse=True):
            if q in self.have or q in self.banned or q in self.s.rows:
                continue
            if self.s.D % q == 0 or not self.cert(q):
                continue
            if pow(z, f + 1, q) != 1 or (z - 1) % q == 0:
                continue
            aq = smallf.get(q)
            if aq is None:
                aq = 1
                if pow(z, f + 1, q * q) == 1 and (z - 1) % (q * q) != 0:
                    aq = 2
            self.parent[q] = z
            self.have.add(q)
            added += 1
            if len(self.parent) >= self.budget:
                break
            added += self.expand(q, aq, depth + 1)
        return added


if __name__ == '__main__':
    KIDS, DB = load()
    h = int(sys.argv[1])
    roots = [int(x) for x in sys.argv[2].split(',')]
    head = int(sys.argv[3]) if len(sys.argv) > 3 else 256
    KIDS = KIDS
    b = Builder(h, roots, budget=5000, depth=12)
    b.head = head
    val, closed = b.run()
    out = {'h': h, 'roots': list(b.roots), 'head': b.head,
           'owners': sorted([q, z] for q, z in b.parent.items()),
           'digits': len(str(val)) - 1, 'closed': closed}
    (HERE / f'built_h{h}.json').write_text(json.dumps(out))
    print(json.dumps({'h': h, 'digits': len(str(val)) - 1, 'closed': closed,
                      'nodes': len(b.parent)}))
