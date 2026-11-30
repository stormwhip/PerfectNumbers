"""Witness-driven forest growth prototype on selected (19,30) cells.

Start from the cell's exact State and the certified prime roots of D.  Each
round: for every current node, take its first admissible plain exponent option
(and its first Euler option when z = 1 mod 4), strip the current support U from
sig_odd(z,f), partially factor the residual, and attach every certified prime
factor as an owner child.  Then recompute Compose.Forest.  This is the frozen
factor-chain accounting; it never uses an unfactored composite as a prime.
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
import PrimeCheck as pc

B = Lib.B
TWO64 = 2**64


class Growth:
    def __init__(self, key, head=32, sieve_lim=10**6, factor_bits=110):
        self.key = key
        c = json.loads((HERE / 'Cells.json').read_text())[key]
        self.c = c
        self.rows = [(int(z), int(e)) for z, e in c['rows']]
        self.st = C.State(self.rows)
        self.head = head
        self.roots = [int(p) for p, d in c['known']]
        for p in self.roots:
            assert self.st.D % p == 0
        self.owners = {}          # child -> parent
        self.h = {p: max(1, C.valuation(self.st.D, p)) for p in self.roots}
        self.bad = self.st.bad
        self.small = Lib.prime_list(sieve_lim)
        self.sieve_lim = sieve_lim

    # ---------- factorisation ----------
    def partial_factor(self, n, lim):
        """Trial divide n by primes <= lim; return (found dict, cofactor)."""
        found = {}
        for p in self.small:
            if n % p == 0:
                d = Lib.val(n, p)
                found[p] = d
                n //= p**d
                if n == 1:
                    break
        return found, n

    def add_children(self, new_nodes, limit):
        """Attach certified primes found in sigma residuals as owner children."""
        added = 0
        for z in new_nodes:
            h = self.h[z]
            opts = []
            f = h + h % 2                  # node's smallest plain option
            opts.append((f, 0))
            if z % 4 == 1:                  # admissible Euler option
                fe = h + ((1 - h) % 4)
                if fe != f:
                    opts.append((fe, 1))
            U = self.st.X * self.st.D * prod(self.owners)
            for f, kind in opts:
                if f > 400:
                    continue
                S = C.sig_odd(z, f)
                Cc = C.nonsupport(S, U)
                if Cc == 1:
                    continue
                found, rest = self.partial_factor(Cc, limit)
                cand = dict(found)
                if rest > 1 and rest < TWO64 and pc.prime64(rest):
                    cand[rest] = 1
                if not cand:
                    continue
                a0 = None
                for q, d in cand.items():
                    if q in self.st.rows or q in self.owners or q in self.roots:
                        continue
                    if self.st.D % q == 0:
                        continue
                    a = C.valuation(S, q)
                    self.owners[q] = z
                    self.h[q] = a
                    added += 1
        return added

    def bound(self, head=None):
        fo = C.Forest(self.st, self.roots, self.owners, head or self.head)
        low, mark = fo.lower()
        return low, mark

    def run(self, rounds=4, per_round_new=None, verbose=True):
        log = []
        for r in range(rounds):
            V = self.roots + list(self.owners)
            new_nodes = V if per_round_new is None else (V if r == 0 else per_round_new)
            t0 = time.time()
            added = self.add_children(new_nodes, self.sieve_lim)
            low, mark = self.bound()
            log.append((r, len(V), added, low.bit_length(), round(time.time() - t0, 2)))
            if verbose:
                print('  round %d nodes=%d added=%d bound_bits=%d (%.1fs)'
                      % (r, len(V), added, low.bit_length(), time.time() - t0), flush=True)
            per_round_new = [q for q in self.owners if q not in
                             set(V)]
            if added == 0:
                break
        return low, mark, log


if __name__ == '__main__':
    keys = sys.argv[1:] or ['18_89', '18_97', '12_134', '1_102', '12_138',
                            '18_98', '1_100', '18_102']
    for key in keys:
        print('== cell', key, flush=True)
        g = Growth(key, head=32, sieve_lim=10**6)
        low0, _ = g.bound()
        print('  roots=%d plain_bits=%d' % (len(g.roots), low0.bit_length()), flush=True)
        low, mark, log = g.run(rounds=3)
        print('  FINAL bits=%d closed=%s nodes=%d' % (low.bit_length(), low > B,
                                                      len(g.roots) + len(g.owners)), flush=True)
