"""Discovery-only greedy forest inflater for root-31 exact rows. Never an acceptance input.

Uses the frozen DP (Compose.Forest) only as a search guide; the sealed packet is
replayed by ForestVerify.py / Check31Forest.py, which reconstruct everything.
"""
import sys
from pathlib import Path
from math import gcd, prod
from functools import cache

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, state as row_state, valuation, sigma  # noqa: E402
from PivotCheck import C  # noqa: E402

import sympy
from sympy.ntheory import factorint

SMALL_PRIMES = tuple(sympy.primerange(2, 10 ** 6))
CERT_CAP = 2 ** 64


def trial(n, bound=10 ** 6):
    """Return (small prime factor dict, cofactor)."""
    fac = {}
    for p in SMALL_PRIMES:
        if p > bound:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            fac[p] = e
        if n == 1:
            break
    return fac, n


def usable_factors(n, maxbits=170, budget=None):
    """Prime factors of n that can be certified without ECPP (q < 2**64), plus leftover.

    Only trial division and (for small cofactors) complete factorisation are used.
    """
    small, cof = trial(n)
    out = {p: e for p, e in small.items() if p < CERT_CAP}
    big_small = {p: e for p, e in small.items() if p >= CERT_CAP}
    if cof > 1 and cof.bit_length() <= maxbits:
        try:
            f2 = factorint(cof, use_ecm=True)
        except Exception:
            f2 = None
        if f2 is not None and prod(p ** e for p, e in f2.items()) == cof:
            cof = 1
            for p, e in f2.items():
                if p < CERT_CAP:
                    out[p] = out.get(p, 0) + e
                else:
                    big_small[p] = big_small.get(p, 0) + e
    return out, cof, big_small


class Grower:
    def __init__(self, row, roots):
        self.row = tuple(row)
        self.s = C.State(list(row))
        self.roots = tuple(sorted(roots))
        assert all(self.s.D % q == 0 for q in self.roots)
        self.owners = {}
        self.banned = set(BANNED) | set(dict(row))
        self.present = set(self.s.present)
        self._fcache = {}

    def forest(self, head):
        return C.Forest(self.s, self.roots, dict(self.owners), head, record=True)

    def bound(self, head):
        F = self.forest(head)
        b, w = F.lower()
        return b, w, F

    def candidates(self, z, f):
        return valuation(sigma(z, f), z)

    def add_children(self, F, z, f, maxadd=200):
        """Add certifiable prime factors of sigma(z,f) as owners of z."""
        S = sigma(z, f)
        key = (z, f)
        if key not in self._fcache:
            self._fcache[key] = usable_factors(S)
        small, cof, bigsmall = self._fcache[key]
        V = set(self.roots) | set(self.owners)
        U2 = set()
        for q in V:
            U2.add(q)
        banned = self.banned
        added = []
        for q in sorted(small, reverse=True):
            if len(added) >= maxadd:
                break
            if q in V or q in banned or q in self.present or q in self.s.rows:
                continue
            if self.s.D % q == 0:
                continue
            # owner must divide sigma_odd(z,f) at some exponent
            a = valuation(S, q)
            if not a:
                continue
            self.owners[q] = z
            V.add(q)
            added.append((q, a))
        return added

    def grow(self, head, rounds=40, verbose=False):
        cur = None
        best = 0
        for it in range(rounds):
            b, w, F = self.bound(head)
            if verbose:
                print('round', it, 'digits', len(str(b)) - 1, 'nodes', len(self.owners), flush=True)
            if b > best:
                best = b
                cur = (list(self.roots), dict(self.owners), head)
            if b > B:
                return b, cur, F
            if w is None:
                break
            # walk the binding witness path and inflate the cofactor nodes
            path = list(F.witness(w))
            progressed = False
            for (z, f, Cc) in path:
                if not Cc or Cc <= 1:
                    continue
                if z in self.s.rows or z in self.s.bad:
                    continue
                S = sigma(z, f)
                # add all certifiable small prime factors of sigma(z,f)
                before = len(self.owners)
                added = self.add_children(F, z, f)
                # also account: if the leftover C itself is a prime < 2**64 -> certifiable
                if not added and Cc > 1 and Cc < CERT_CAP and sympy.isprime(Cc):
                    q = Cc
                    if (q not in self.owners and q not in self.roots and q not in self.banned
                            and q not in self.present and q not in self.s.rows and self.s.D % q):
                        self.owners[q] = z
                        added = [(q, valuation(S, q))]
                if len(self.owners) != before:
                    progressed = True
                    break
            if not progressed:
                break
        b, w, F = self.bound(head)
        if b > best:
            best, cur = b, (list(self.roots), dict(self.owners), head)
        return best, cur, F


if __name__ == '__main__':
    import json
    rows = {
        4: [3, 5, 37861, 63601],
        6: [3, 2180921, 604842197],
        130: [3, 263, 5503, 77291],
        172: [3, 9343, 25951],
        178: [3, 359],
        282: [3],
    }
    heads = [int(x) for x in (sys.argv[1:] or [64])]
    for h, roots in rows.items():
        for head in heads:
            g = Grower(((31, 2), (331, h)), roots)
            b, cur, F = g.grow(head, rounds=30, verbose=True)
            print(json.dumps({'first': h, 'head': head, 'digits': len(str(b)) - 1,
                              'closed': b > B, 'owners': len(g.owners),
                              'roots': cur[0] if cur else None}), flush=True)
