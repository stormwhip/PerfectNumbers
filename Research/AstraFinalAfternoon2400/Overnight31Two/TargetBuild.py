"""Discovery-only target-driven sigma-chain tree for one root-31 exact row.

Recursion: for a node z at acquired exponent a the DP checks candidate exponents
f = a, a+2, ...  Each such candidate must by itself reach the node's target, so
the exponential family of candidate values is budgeted top-down.  Children are
bank-certified prime divisors of sigma(z,f) below 2**64 (deterministic MR); larger
children are used only when a sealed ECPP chain exists in the harvest.
"""
import json
import sys
import time
from collections import defaultdict
from math import gcd, log10
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, valuation, permitted  # noqa: E402
from PivotCheck import C  # noqa: E402
import sympy

CERT_CAP = 2 ** 64
SMALL_PRIMES = tuple(sympy.primerange(2, 10 ** 6))
LOG10_2 = log10(2)


def digits(n):
    return len(str(n)) - 1


class Target:
    def __init__(self, h, roots, cert_keys, bank, head, maxnodes=6000):
        self.s = C.State([(31, 2), (331, h)])
        self.roots = tuple(sorted(z for z in roots if self.s.D % z == 0))
        self.cert_keys = cert_keys
        self.bank = bank
        self.head = head
        self.maxnodes = maxnodes
        self.parent = {}
        self.have = set(self.roots)
        self.banned = set(BANNED) | set(dict(self.s.rows)) | set(self.s.present)
        self.t0 = time.time()
        self._sf = {}
        self.valuations = {}
        self.logcache = {}

    # ---------- helpers ----------
    def lz(self, z):
        if z in self.logcache:
            return self.logcache[z]
        v = log10(z) if z < 10 else (len(str(z)) - 1) + log10(int(str(z)[:18]) / 10 ** 17) / 1.0
        # simpler: use exact digit count with mantissa-free conservative value
        v = float(len(str(z)) - 1)
        self.logcache[z] = v
        return v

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
        self._sf[key] = (out, found, rem)
        return self._sf[key]

    def f_tail(self, f0):
        """The tail exponent reached after `head` permitted candidates from f0."""
        f = f0 + (f0 % 2)
        count = 0
        while count < self.head:
            if permitted_public(f, None):
                pass
            f += 2
            count += 1
        return f

    def candidate_span(self, z, f0):
        """List of the first `head` permitted candidate exponents."""
        out = []
        f = f0 + (f0 % 2)
        bad = self.s.bad
        while len(out) < self.head:
            if all(((f + 1) % b if z % b == 1 else pow(z, f + 1, b) != 1) for b in bad):
                out.append(f)
            f += 2
        return out

    # ---------- construction ----------
    def attach(self, q, z):
        self.parent[q] = z
        self.have.add(q)

    def fill(self, z, a, target, depth=0, maxdepth=14):
        """Attach children so that node(z,a) is hoped to reach ~10**target."""
        if target <= 0 or depth > maxdepth or len(self.parent) >= self.maxnodes:
            return
        f0 = a + (a % 2)
        cands = self.candidate_span(z, f0)
        L = self.lz(z)
        for f in cands:
            if 2 * f * L >= target:  # natural z^{2f} already large enough
                continue
            facs, allf, rem = self.sigma_factors(z, f)
            declared = []
            for q in facs:
                aq = self.valuation_sigma(z, f, q)
                self.attach(q, z)
                declared.append((q, aq))
            # rough estimate of candidate value in digits
            est = f * L
            for q, aq in declared:
                est += max(4 * self.lz(q), aq * self.lz(q))
            if rem > 1:
                est += digits(rem)
            deficit = target - est
            if deficit <= 0:
                continue
            # distribute deficit among declared children by their log size
            tot = sum(self.lz(q) for q, _ in declared)
            if tot <= 0:
                continue
            for q, aq in declared:
                share = deficit * self.lz(q) / tot * 1.25 + 2
                self.fill(q, aq, share, depth + 1, maxdepth)

    def build(self, targets):
        for root, t in zip(self.roots, targets):
            self.fill(root, valuation(self.s.D, root), t)

    def evaluate(self):
        F = C.Forest(self.s, list(self.roots), list(self.parent.items()), self.head, record=True)
        b, w = F.lower()
        return b, w, F


def main():
    import argparse
    sys.path.insert(0, str(HERE))
    from BankBuild import Bank, load_cert_keys
    ap = argparse.ArgumentParser()
    ap.add_argument('h', type=int)
    ap.add_argument('roots')
    ap.add_argument('--head', type=int, default=128)
    ap.add_argument('--maxnodes', type=int, default=6000)
    ap.add_argument('--targets', default='')
    a = ap.parse_args()
    bank = Bank()
    keys = load_cert_keys()
    T = Target(a.h, [int(x) for x in a.roots.split(',')], keys, bank, a.head, a.maxnodes)
    base = digits(T.s.X * T.s.D)
    # default targets: spread the remaining digits over the roots by capacity
    caps = []
    for root in T.roots:
        span = T.candidate_span(root, valuation(T.s.D, root))
        caps.append(span[-1] * T.lz(root))
    need = 2400 - base + 40
    if a.targets:
        targets = [int(x) for x in a.targets.split(',')]
    else:
        tot = sum(caps)
        targets = [max(5, need * c / tot) for c in caps]
    print('base', base, 'caps', [round(c) for c in caps], 'targets', [round(x) for x in targets], flush=True)
    T.build(targets)
    b, w, F = T.evaluate()
    print('built', json.dumps({'digits': digits(b), 'closed': b > B,
                               'nodes': len(T.parent), 'bank': bank.calls,
                               't': round(time.time() - T.t0, 1)}), flush=True)
    # light repair: expand witness candidates
    for it in range(60):
        if b > B:
            break
        if w is None:
            break
        grew = False
        for (z, f, Cc) in F.witness(w):
            if z in T.s.rows or z in T.banned:
                continue
            n0 = len(T.parent)
            span_target = digits(b) + 60
            T.fill(z, f, span_target, depth=1)
            if len(T.parent) > n0:
                grew = True
                break
        if not grew:
            break
        b, w, F = T.evaluate()
        print('repair', it, 'digits', digits(b), 'nodes', len(T.parent),
              't', round(time.time() - T.t0, 1), flush=True)
    out = {'h': a.h, 'roots': list(T.roots), 'head': T.head,
           'owners': sorted([q, z] for q, z in T.parent.items()),
           'digits': digits(b), 'closed': b > B}
    (HERE / f'target_h{a.h}.json').write_text(json.dumps(out))
    print(json.dumps({'h': a.h, 'digits': digits(b), 'closed': b > B,
                      'nodes': len(T.parent)}))
    bank.close()


if __name__ == '__main__':
    main()
