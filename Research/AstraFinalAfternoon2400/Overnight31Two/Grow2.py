"""Discovery-only recursive forest inflater for root-31 exact rows.

Not an acceptance input.  The sealed packet is replayed by ForestVerify.py and
Check31Forest.py which rebuild every domain from the frozen row.
"""
import sys
import time
from pathlib import Path
from math import gcd, prod

HERE = Path(__file__).resolve().parent
R = HERE.parents[1]
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ThirtyOne'), str(R / 'Session20261126')]
from Replay import B, BANNED, sigma, valuation  # noqa: E402
from PivotCheck import C  # noqa: E402
import sympy
from sympy import factorint

SMALL_PRIMES = tuple(sympy.primerange(2, 10 ** 6))
CERT_CAP = 2 ** 64


class Grower:
    def __init__(self, row, roots, head):
        self.row = tuple(row)
        self.s = C.State(list(row))
        self.roots = tuple(sorted(roots))
        assert all(self.s.D % q == 0 for q in self.roots), 'root not compelled'
        self.head = head
        self.owners = {}
        self.forbidden = set(BANNED) | set(dict(row)) | set(self.s.present)
        self._fac = {}
        self.factor_attempts = 0

    # ---- factoring helpers (discovery only) ----
    def factors_small(self, n, bits=130):
        """Prime factors < 2**64 of n found by trial division plus small complete factorisation."""
        key = n
        if key in self._fac:
            return self._fac[key]
        fac = {}
        cof = n
        for p in SMALL_PRIMES:
            if cof % p == 0:
                e = 0
                while cof % p == 0:
                    cof //= p
                    e += 1
                fac[p] = e
            if cof == 1:
                break
        if cof > 1 and cof.bit_length() <= bits:
            self.factor_attempts += 1
            try:
                f2 = factorint(cof)
            except Exception:
                f2 = None
            if f2 and prod(p ** e for p, e in f2.items()) == cof:
                cof = 1
                for p, e in f2.items():
                    fac[p] = fac.get(p, 0) + e
        out = {p: e for p, e in fac.items() if p < CERT_CAP}
        self._fac[key] = (out, cof)
        return out, cof

    def add_children(self, z, f, depth, maxdepth):
        S = sigma(z, f)
        small, cof = self.factors_small(S)
        V = set(self.roots) | set(self.owners)
        added = []
        for q in sorted(small, reverse=True):
            if q in V or q in self.forbidden or self.s.D % q == 0:
                continue
            a = valuation(S, q)
            if not a:
                continue
            self.owners[q] = z
            V.add(q)
            added.append((q, a))
        if depth < maxdepth:
            for q, a in added:
                f0 = a + (a % 2)
                self.expand(q, f0, depth + 1, maxdepth)
        return added

    def expand(self, z, f, depth, maxdepth):
        """Declare certifiable prime factors of sigma_odd(z,f) as children of z."""
        if z in self.forbidden or z in self.s.rows:
            return []
        return self.add_children(z, f, depth, maxdepth)

    # ---- DP ----
    def bound(self):
        F = C.Forest(self.s, self.roots, dict(self.owners), self.head, record=True)
        b, w = F.lower()
        return b, w, F

    def grow(self, rounds=60, maxdepth=6, timelimit=600.0, verbose=True):
        t0 = time.time()
        best = 0
        beststate = None
        for it in range(rounds):
            b, w, F = self.bound()
            if b > best:
                best = b
                beststate = (list(self.roots), dict(self.owners), self.head)
            if verbose:
                print(f'  round {it}: digits {len(str(b)) - 1} owners {len(self.owners)} '
                      f't={round(time.time() - t0, 1)}s', flush=True)
            if b > B:
                return b, beststate, True
            if w is None:
                break
            path = list(F.witness(w))
            grew = False
            for (z, f, Cc) in path:
                if not Cc or Cc <= 1:
                    continue
                if z in self.forbidden or z in self.s.rows:
                    continue
                n0 = len(self.owners)
                self.expand(z, f, 0, maxdepth)
                if len(self.owners) > n0:
                    grew = True
            if not grew:
                break
            if time.time() - t0 > timelimit:
                break
        b, w, F = self.bound()
        if b >= best:
            best, beststate = b, (list(self.roots), dict(self.owners), self.head)
        return best, beststate, b > B


def main():
    import json
    cases = {
        4: [3, 5, 37861, 63601],
        6: [3, 2180921, 604842197],
        130: [3, 263, 5503, 77291],
        172: [3, 9343, 25951],
        178: [3, 359],
        282: [3],
    }
    which = [int(x) for x in sys.argv[1:]] or list(cases)
    out = {}
    for h in which:
        for head in (16, 64, 256, 1024):
            g = Grower(((31, 2), (331, h)), cases[h], head)
            b, st, closed = g.grow(rounds=40, maxdepth=7)
            print(json.dumps({'first': h, 'head': head, 'digits': len(str(b)) - 1,
                              'closed': closed, 'owners': len(g.owners),
                              'facs': g.factor_attempts}), flush=True)
            out[(h, head)] = (b, st, closed, g)
            if closed:
                break
    # persist best states
    (HERE / 'grow_states.json').write_text(json.dumps(
        {f'{h}:{head}': {'row': [[31, 2], [331, h]], 'roots': st[0],
                         'owners': sorted([q, z] for q, z in st[1].items()),
                         'head': st[2], 'digits': len(str(b)) - 1, 'closed': closed}
         for (h, head), (b, st, closed, g) in out.items() if st}, default=list))


if __name__ == '__main__':
    main()
