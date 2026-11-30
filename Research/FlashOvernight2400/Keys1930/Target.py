"""Targeted attack on the nearest open (19,30) cells.

For each cell:
  phase U: factor the unfactored cofactor U of the exact D by ECM (sympy,
           discovery only), collecting certified primes < 2^64; each becomes a
           new compelled root with h = v_p(D).
  phase G: witness-driven forest growth (Compose.Forest) with an extended
           residual factoriser (trial division + ECM on small cofactors).
Bound = max(forest_low * K_eff, Euler-branch square-completion bound).

All discovery-side prime claims are re-checked with deterministic Miller-Rabin
(prime64); composite leftovers are discarded.  Writes Target.json.
"""
from pathlib import Path
import json
import sys
import time
from math import prod

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C
from PrimeCheck import prime64

B = Lib.B
TWO64 = 2**64
cells = json.loads((HERE / 'Cells.json').read_text())
growth = json.loads((HERE / 'Growth.json').read_text()) if (HERE / 'Growth.json').exists() else {}
_small = Lib.prime_list(10**6)

from sympy.ntheory.ecm import _ecm_one_factor
from sympy import factorint


def ecm_split(m, B1, B2, curves):
    try:
        g = _ecm_one_factor(m, B1=B1, B2=B2, max_curve=curves)
    except Exception:
        return None
    if g and 1 < g < m:
        return int(g)
    return None


def find_factors(n, budget=15.0, B1=2000, B2=20000, curves=20, min_bits=20):
    """Certified primes < 2^64 dividing n, deterministic-verified."""
    found = {}
    for p in _small:
        if n % p == 0:
            d = Lib.val(n, p)
            found[p] = found.get(p, 0) + d
            n //= p**d
            if n == 1:
                return found
    if n == 1:
        return found
    stack = [n]
    t0 = time.time()
    while stack and time.time() - t0 < budget:
        m = stack.pop()
        if m == 1:
            continue
        if m < TWO64:
            if prime64(m):
                found[m] = found.get(m, 0) + 1
            else:
                for q, d in factorint(m).items():
                    q = int(q)
                    if q < TWO64 and prime64(q):
                        found[q] = found.get(q, 0) + d
            continue
        g = ecm_split(m, B1, B2, curves)
        if g is None and time.time() - t0 < budget * 0.6:
            g = ecm_split(m, B1 * 4, B2 * 4, curves)
        if g:
            stack.append(g)
            stack.append(m // g)
        # else: unfactored composite, discard
    return found


class Cell:
    def __init__(self, key, head=48):
        self.key = key
        self.c = cells[key]
        self.rows = [(int(z), int(e)) for z, e in self.c['rows']]
        self.st = C.State(self.rows)
        assert str(self.st.D) == self.c['D']
        self.head = head
        self.roots = [int(p) for p, d in self.c['known']]
        for p in self.roots:
            assert self.st.D % p == 0
        self.U = int(self.c['U'])
        self.owners = {}
        self.h = {p: max(1, C.valuation(self.st.D, p)) for p in self.roots}
        self.rowprimes = set(p for p, e in self.rows)
        self.B = B

    def add_u_roots(self, budget=15.0):
        if self.U == 1:
            return 0
        found = find_factors(self.U, budget=budget)
        added = 0
        for q, d in found.items():
            if q in self.rowprimes or q in self.roots:
                continue
            if self.st.D % q != 0:
                continue
            self.roots.append(q)
            self.h[q] = C.valuation(self.st.D, q)
            added += 1
        return added

    def factor_residual(self, Cc, budget=1.5):
        return find_factors(Cc, budget=budget, B1=500, B2=5000, curves=12)

    def add_children(self, nodes, extra_options=1):
        added = 0
        for z in nodes:
            h = self.h.get(z, 1)
            opts = [(h + h % 2 + 2 * k, 0) for k in range(extra_options)]
            if z % 4 == 1:
                fe = h + ((1 - h) % 4)
                base_f = set(o[0] for o in opts)
                for k in range(extra_options):
                    if fe + 4 * k not in base_f:
                        opts.append((fe + 4 * k, 1))
            for f, kind in opts:
                if f > 1000:
                    continue
                S = C.sig_odd(z, f)
                U = self.st.X * self.st.D * prod(self.owners)
                Cc = C.nonsupport(S, U)
                if Cc == 1:
                    continue
                found = self.factor_residual(Cc)
                for q in found:
                    if q in self.rowprimes or q in self.owners or q in self.roots:
                        continue
                    if self.st.D % q == 0:
                        continue
                    a = C.valuation(S, q)
                    self.owners[q] = z
                    self.h[q] = a
                    added += 1
        return added

    def bound(self):
        fo = C.Forest(self.st, self.roots, self.owners, self.head)
        return fo.lower()[0], fo.lower()[1]

    def k_eff(self):
        U = self.U
        if U == 1 or self.c['U_square']:
            return 1
        if self.c['fixed_euler'] or U % 4 == 3:
            return Lib.next_prime_above(int(self.c['sieve']))
        return 1

    def euler_bound(self):
        return int(self.c['bound'])


def run(key, u_budget=15.0, rounds=6, cell_budget=110.0, verbose=True):
    t0 = time.time()
    g = Cell(key)
    uadd = g.add_u_roots(u_budget)
    best = g.euler_bound()
    best_owners = {}
    best_low = None
    low, _ = g.bound()
    val = low * g.k_eff()
    if val > best:
        best, best_low, best_owners = val, low, {}
    hist = []
    for r in range(rounds):
        if time.time() - t0 > cell_budget:
            break
        nodes = g.roots + list(g.owners)
        added = g.add_children(nodes)
        low, _ = g.bound()
        val = low * g.k_eff()
        hist.append((len(g.roots) + len(g.owners), added, low.bit_length(), val.bit_length()))
        if val > best:
            best, best_low, best_owners = val, low, dict(g.owners)
        if verbose:
            print('   %s r%d nodes=%d(+%d) added=%d low=%d val=%d closed=%s (%.0fs)'
                  % (key, r, len(g.roots) + len(g.owners), uadd, added,
                     low.bit_length(), val.bit_length(), best > B, time.time() - t0),
                  flush=True)
        if added == 0:
            break
        if best > B and best.bit_length() > B.bit_length() + 40:
            break
    rec = {'key': key, 'u_added': uadd, 'roots': g.roots,
           'owners': [[int(q), int(z)] for q, z in best_owners.items()],
           'best': str(best), 'best_bits': best.bit_length(),
           'best_low': str(best_low) if best_low is not None else None,
           'k_eff': str(g.k_eff()), 'closed': best > B, 'hist': hist,
           'time': round(time.time() - t0, 1)}
    return rec


if __name__ == '__main__':
    keys = sys.argv[1:]
    if not keys:
        keys = ['18_90', '12_138', '18_92', '1_94', '18_74', '1_90', '18_102',
                '1_96', '1_86', '18_96', '18_77', '18_86', '12_136', '12_130',
                '12_116', '12_124', '18_100', '18_93', '12_118', '18_85']
    out = json.loads((HERE / 'Target.json').read_text()) if (HERE / 'Target.json').exists() else {}
    for key in keys:
        print('==', key, flush=True)
        rec = run(key)
        print('   RESULT %s best_bits=%d closed=%s u_added=%d nodes=%d (%.0fs)'
              % (key, rec['best_bits'], rec['closed'], rec['u_added'],
                 len(rec['roots']) + len(rec['owners']), rec['time']), flush=True)
        out[key] = rec
        (HERE / 'Target.json').write_text(json.dumps(out, indent=0))
    print('wrote Target.json', flush=True)
