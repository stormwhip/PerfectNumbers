"""Witness-driven forest growth on all 214 exact (19,30) cells.

For each cell: roots = certified prime divisors of its exact D (from the
complete 10^7 trial division in Cells.json), owner children discovered by
partial factorisation of sigma residuals sigma(z^f) for the first admissible
plain/Euler exponent option.  Every node is a certified prime < 2^64; every
edge (child->parent) means child | sigma(parent^f) for the parent's tested
option.  The bound is recomputed with frozen Compose.Forest after every round
and the maximum over rounds is recorded.

Writes Growth.json and prints a compact summary.  Nothing is called closed
unless the exact integer bound is > 10^2400.
"""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C

B = Lib.B
cells = json.loads((HERE / 'Cells.json').read_text())


class Cell:
    def __init__(self, key, head=32, sieve_lim=10**6):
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
        self.small = Lib.prime_list(sieve_lim)

    def partial_factor(self, n, lim=10**6):
        found = {}
        for p in self.small:
            if n % p == 0:
                d = Lib.val(n, p)
                found[p] = d
                n //= p**d
                if n == 1:
                    break
        return found, n

    def add_children(self, nodes):
        added = 0
        for z in nodes:
            h = self.h.get(z, 1)
            opts = [(h + h % 2, 0)]
            if z % 4 == 1:
                fe = h + ((1 - h) % 4)
                if fe != opts[0][0]:
                    opts.append((fe, 1))
            for f, kind in opts:
                if f > 600:
                    continue
                S = C.sig_odd(z, f)
                U = self.st.X * self.st.D * _prod(self.owners)
                Cc = C.nonsupport(S, U)
                if Cc == 1:
                    continue
                found, rest = self.partial_factor(Cc)
                cand = dict(found)
                if rest > 1 and rest < 2**64 and _prime64(rest):
                    cand[rest] = 1
                for q in cand:
                    if q in self.rows_primes or q in self.owners or q in self.roots:
                        continue
                    if self.st.D % q == 0:
                        continue
                    a = C.valuation(S, q)
                    self.owners[q] = z
                    self.h[q] = a
                    added += 1
        return added

    def prepare(self):
        self.rows_primes = set(p for p, e in self.rows)

    def bound(self):
        fo = C.Forest(self.st, self.roots, self.owners, self.head)
        low, mark = fo.lower()
        return low, mark


from math import prod as _prod
from PrimeCheck import prime64 as _prime64


def run_cell(key, rounds=4, head=32, node_cap=1200):
    t0 = time.time()
    g = Cell(key, head=head)
    g.prepare()
    low0, _ = g.bound()
    best = low0
    best_owners = {}
    history = [low0.bit_length()]
    for r in range(rounds):
        if len(g.owners) >= node_cap:
            break
        new_nodes = g.roots + list(g.owners)
        added = g.add_children(new_nodes)
        low, mark = g.bound()
        history.append(low.bit_length())
        if low > best:
            best = low
            best_owners = dict(g.owners)
        if added == 0:
            break
    return {'key': key, 'roots': len(g.roots),
            'nodes': len(g.roots) + len(best_owners),
            'owners': best_owners, 'history': history,
            'best_bits': best.bit_length(), 'closed': best > B,
            'time': round(time.time() - t0, 2)}, best


if __name__ == '__main__':
    import heapq
    out = {}
    closed = []
    open_rows = []
    t0 = time.time()
    for i, key in enumerate(sorted(cells, key=lambda k: tuple(map(int, k.split('_'))))):
        rec, best = run_cell(key)
        out[key] = {'roots': rec['roots'], 'nodes': rec['nodes'],
                    'history': rec['history'], 'best_bits': rec['best_bits'],
                    'closed': rec['closed'],
                    'owners': [[int(q), int(z)] for q, z in rec['owners'].items()]}
        if rec['closed']:
            closed.append(key)
        else:
            e = 0
            y = best
            while y <= B:
                y *= 2
                e += 1
            open_rows.append((e, key, rec['best_bits'], rec['roots'], rec['nodes']))
    (HERE / 'Growth.json').write_text(json.dumps(out, indent=0))
    print('growth run %.1fs' % (time.time() - t0), flush=True)
    print('CLOSED: %d / %d' % (len(closed), len(out)), flush=True)
    print(closed, flush=True)
    open_rows.sort()
    print('OPEN: %d' % len(open_rows), flush=True)
    for e, key, bits, r, n in open_rows[:30]:
        print('  %-7s gapbits=%4d best=%4d roots=%3d nodes=%4d'
              % (key, e, bits, r, n), flush=True)
    print('...', flush=True)
    for e, key, bits, r, n in open_rows[-8:]:
        print('  %-7s gapbits=%4d best=%4d roots=%3d nodes=%4d'
              % (key, e, bits, r, n), flush=True)
