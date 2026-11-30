"""Deep witness-driven forest growth on selected hard (19,30) cells.

Discovery-only (sympy allowed here: it never enters the certificate; every
node written to a certificate is a <2^64 deterministic prime).  Extends the
residual factorisation beyond 10^6 trial division by exact factorint on small
cofactors, and runs more rounds.  Final bound = forest_low * K_eff with
K_eff the unknown-kernel-prime parity gain (valid when U is non-square and
fixed_euler holds or U % 4 == 3).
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
_small = Lib.prime_list(10**6)


def factor_residual(Cc, extra_bits=130):
    """Return dict of certified primes <2^64 dividing Cc (trial + factorint on
    small cofactors); the unfactored rest is discarded."""
    found = {}
    n = Cc
    for p in _small:
        if n % p == 0:
            d = Lib.val(n, p)
            found[p] = d
            n //= p**d
            if n == 1:
                return found
    if n == 1:
        return found
    if n < TWO64:
        if prime64(n):
            found[n] = found.get(n, 0) + 1
            return found
    if n.bit_length() > extra_bits:
        return found
    try:
        from sympy import factorint
        fac = factorint(n)
    except Exception:
        return found
    for q, d in fac.items():
        q = int(q)
        if q < TWO64 and prime64(q):
            found[q] = found.get(q, 0) + d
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
        self.owners = {}
        self.h = {p: max(1, C.valuation(self.st.D, p)) for p in self.roots}
        self.rowprimes = set(p for p, e in self.rows)
        self.U = int(self.c['U'])

    def add_children(self, nodes, extra_options=1):
        added = 0
        for z in nodes:
            h = self.h.get(z, 1)
            opts = []
            f = h + h % 2
            for k in range(extra_options):
                opts.append((f + 2 * k, 0))
            if z % 4 == 1:
                fe = h + ((1 - h) % 4)
                for k in range(extra_options):
                    if (fe + 4 * k) not in [o[0] for o in opts]:
                        opts.append((fe + 4 * k, 1))
            for f, kind in opts:
                if f > 1000:
                    continue
                S = C.sig_odd(z, f)
                U = self.st.X * self.st.D * _prod(self.owners)
                Cc = C.nonsupport(S, U)
                if Cc == 1:
                    continue
                found = factor_residual(Cc)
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
        return fo.lower()[0]

    def k_eff(self):
        U = self.U
        if U == 1 or self.c['U_square']:
            return 1
        if self.c['fixed_euler'] or U % 4 == 3:
            return Lib.next_prime_above(int(self.c['sieve']))
        return 1


def _prod(d):
    return prod(d)


def grow(key, rounds=8, head=48, extra_options=1, node_cap=2500, verbose=True):
    g = Cell(key, head=head)
    t0 = time.time()
    best = 0
    best_owners = None
    best_low = None
    plain = g.bound()
    best = plain * g.k_eff()
    best_low = plain
    best_owners = {}
    hist = [best.bit_length()]
    for r in range(rounds):
        if len(g.owners) >= node_cap:
            break
        nodes = g.roots + list(g.owners)
        added = g.add_children(nodes, extra_options=extra_options)
        low = g.bound()
        val = low * g.k_eff()
        hist.append(val.bit_length())
        if val > best:
            best, best_low, best_owners = val, low, dict(g.owners)
        if verbose:
            print('   r%d nodes=%d added=%d low_bits=%d val_bits=%d (%.1fs)'
                  % (r, len(g.roots) + len(g.owners), added, low.bit_length(),
                     val.bit_length(), time.time() - t0), flush=True)
        if added == 0:
            break
    return {'key': key, 'best': best, 'best_low': best_low, 'owners': best_owners,
            'roots': g.roots, 'hist': hist, 'U': g.U, 'k': g.k_eff(),
            'fixed': g.c['fixed_euler'], 'closed': best > B}


if __name__ == '__main__':
    keys = sys.argv[1:]
    if not keys:
        keys = ['12_138', '18_90', '18_92', '18_102', '1_94', '18_74', '1_90',
                '18_96', '1_96', '1_86', '18_86', '18_77', '12_130', '12_116']
    res = {}
    for key in keys:
        print('==', key, flush=True)
        r = grow(key)
        print('   RESULT %s best_bits=%d closed=%s nodes=%d k_eff=%d'
              % (key, r['best'].bit_length(), r['closed'],
                 len(r['roots']) + len(r['owners']), r['k']), flush=True)
        res[key] = {'best_bits': r['best'].bit_length(), 'closed': r['closed'],
                    'best': str(r['best']), 'best_low': str(r['best_low']),
                    'roots': r['roots'],
                    'owners': [[int(q), int(z)] for q, z in r['owners'].items()],
                    'hist': r['hist'], 'k_eff': r['k']}
    old = json.loads((HERE / 'Deep.json').read_text()) if (HERE / 'Deep.json').exists() else {}
    old.update(res)
    (HERE / 'Deep.json').write_text(json.dumps(old, indent=0))
    print('wrote Deep.json', flush=True)
