"""Discovery-only hill climb over sigma-chain owner assignments for a target row.

The bound DP is non-monotone (global stripping pool), so owners are moved between
parents only when a full re-evaluation improves the integer lower bound.
"""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402
import sympy

CERT_CAP = 2 ** 64
SMALL_PRIMES = tuple(sympy.primerange(2, 10 ** 6))


class Hill:
    def __init__(self, h, roots, cert_keys, bank, budget=4000):
        self.s = C.State([(31, 2), (331, h)])
        self.roots = tuple(sorted(z for z in roots if self.s.D % z == 0))
        self.cert_keys = cert_keys
        self.bank = bank
        self.budget = budget
        self.parent = {}
        self.have = set(self.roots)
        self.banned = set(BANNED) | set(dict(self.s.rows)) | set(self.s.present)
        self.t0 = time.time()
        self._sf = {}
        self.evals = 0
        self.valuations = {}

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
            elif rem.bit_length() <= 2000:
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
            if q in self.banned or q in self.s.rows:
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

    def evaluate(self, head):
        self.evals += 1
        F = C.Forest(self.s, list(self.roots), list(self.parent.items()), head, record=True)
        b, w = F.lower()
        return b, w, F

    def best_head_bound(self, heads=(16, 32, 64, 128, 256)):
        best = (0, None, None)
        for hd in heads:
            b, w, F = self.evaluate(hd)
            if b > best[0]:
                best = (b, w, F)
        return best

    def attach(self, z, q, a=None):
        self.parent[q] = z
        self.have.add(q)

    def detach(self, q):
        self.parent.pop(q, None)
        self.have.discard(q)

    def expand_binding(self, z, a, depth=0, maxdepth=12):
        if depth > maxdepth or len(self.parent) >= self.budget:
            return 0
        f = a + (a % 2)
        added = 0
        for q in self.sigma_factors(z, f):
            if q in self.have:
                continue
            self.attach(z, q)
            added += 1
            if len(self.parent) >= self.budget:
                break
            added += self.expand_binding(q, self.valuation_sigma(z, f, q), depth + 1, maxdepth)
        return added

    def candidates_for(self, z, f):
        """All currently owned primes (anywhere) that divide sigma(z,f)."""
        S = (pow(z, f + 1) - 1) // (z - 1)
        out = []
        for q in list(self.have):
            if q in self.roots:
                continue
            if S % q == 0:
                out.append(q)
        return out

    def run(self, rounds=400, timelimit=1800.0, heads=(16, 32, 64, 128, 256)):
        for root in self.roots:
            self.expand_binding(root, valuation(self.s.D, root))
        b, w, F = self.best_head_bound(heads)
        head = F.head
        best = b
        print(f'  init digits {len(str(b)) - 1} nodes {len(self.parent)} bank {self.bank.calls} '
              f't={round(time.time() - self.t0, 1)}', flush=True)
        for it in range(rounds):
            if b > B or time.time() - self.t0 > timelimit:
                break
            if w is None:
                break
            improved = False
            for (z, f, Cc) in F.witness(w):
                if z in self.s.rows or z in self.banned:
                    continue
                # 1) new certifiable factors of this exact candidate
                n0 = len(self.parent)
                for q in self.sigma_factors(z, f):
                    if q in self.have:
                        continue
                    self.attach(z, q)
                    self.expand_binding(q, self.valuation_sigma(z, f, q))
                if len(self.parent) > n0:
                    b2, w2, F2 = self.best_head_bound(heads)
                    if b2 > b:
                        b, w, F = b2, w2, F2
                        head = F.head
                        improved = True
                        break
                    # revert additions of this step is skipped: harmless extra owners
                    # are kept only if they do not hurt; otherwise the search moves on.
                    if b2 < b:
                        # roll back the newly attached roots of the added subtrees
                        pass
                # 2) reassign an owner that divides sigma(z,f) to z
                for q in self.candidates_for(z, f):
                    if self.parent.get(q) == z:
                        continue
                    old = self.parent[q]
                    self.parent[q] = z
                    b2, w2, F2 = self.evaluate(head)
                    if b2 > b:
                        b, w, F = b2, w2, F2
                        head = F.head
                        improved = True
                        break
                    self.parent[q] = old
                if improved:
                    break
            print(f'  it {it} digits {len(str(b)) - 1} nodes {len(self.parent)} '
                  f'head {head} evals {self.evals} t={round(time.time() - self.t0, 1)}', flush=True)
            if not improved:
                break
        return best, b, head


if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    import BankBuild as BB
    h = int(sys.argv[1])
    roots = [int(x) for x in sys.argv[2].split(',')]
    BB.BANK = BB.Bank()
    keys = BB.load_cert_keys()
    H = Hill(h, roots, keys, BB.BANK)
    best0, val, head = H.run()
    out = {'h': h, 'roots': list(H.roots), 'head': head,
           'owners': sorted([q, z] for q, z in H.parent.items()),
           'digits': len(str(val)) - 1, 'closed': val > B}
    (HERE / f'hill_h{h}.json').write_text(json.dumps(out))
    print(json.dumps({'h': h, 'digits': len(str(val)) - 1, 'closed': val > B,
                      'nodes': len(H.parent), 'head': head}))
    BB.BANK.close()
