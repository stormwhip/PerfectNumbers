"""Second growth pass with augmented roots (shared C_12 / C_18 prime factors).

For every (19,30) cell: roots = certified prime divisors of D from the 1e7
trial division PLUS every certified factor of the fibre composite C_f found by
the targeted / shared ECM runs.  Then the same witness-driven growth as
GrowAll (trial division <=1e6 residual factorisation, no ECM).  Writes
Growth2.json with the best graph per cell.
"""
from pathlib import Path
import json
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Lib
import Compose as C
from PrimeCheck import prime64

B = Lib.B
TWO64 = 2**64
cells = json.loads((HERE / 'Cells.json').read_text())
_small = Lib.prime_list(10**6)


def shared_factors():
    out = {1: set(), 2: set(), 12: set(), 18: set()}
    tp = HERE / 'Target.json'
    if tp.exists():
        for rec in json.loads(tp.read_text()).values():
            for fstr, ps in rec.get('cf_found', {}).items():
                out[int(fstr)].update(int(p) for p in ps)
    sp = HERE / 'SharedEcm.json'
    if sp.exists():
        for fstr, d in json.loads(sp.read_text()).items():
            out[int(fstr)].update(int(p) for p in d)
    return out


class Cell:
    def __init__(self, key, extra_roots, head=32):
        self.key = key
        self.c = cells[key]
        self.f = int(self.c['f'])
        self.rows = [(int(z), int(e)) for z, e in self.c['rows']]
        self.st = C.State(self.rows)
        assert str(self.st.D) == self.c['D']
        self.head = head
        self.roots = [int(p) for p, d in self.c['known']]
        for p in extra_roots:
            if self.st.D % p == 0 and p not in self.roots and prime64(p):
                self.roots.append(p)
        for p in self.roots:
            assert self.st.D % p == 0
        self.owners = {}
        self.h = {p: max(1, C.valuation(self.st.D, p)) for p in self.roots}
        self.rowprimes = set(p for p, e in self.rows)
        self.U = int(self.c['U'])

    def partial_factor(self, n):
        found = {}
        for p in _small:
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
                if rest > 1 and rest < TWO64 and prime64(rest):
                    cand[rest] = 1
                for q in cand:
                    if q in self.rowprimes or q in self.owners or q in self.roots:
                        continue
                    if self.st.D % q == 0:
                        continue
                    a = C.valuation(S, q)
                    self.owners[q] = z
                    self.h[q] = a
                    added += 1
        return added

    def k_eff(self):
        U = self.U
        if U == 1 or self.c['U_square']:
            return 1
        if self.c['fixed_euler'] or U % 4 == 3:
            return Lib.next_prime_above(int(self.c['sieve']))
        return 1


def _prod(d):
    from math import prod
    return prod(d)


def run_cell(key, extra, rounds=4):
    g = Cell(key, extra.get(int(cells[key]['f']), ()))
    best = int(cells[key]['bound'])
    low, _ = C.Forest(g.st, g.roots, g.owners, g.head).lower()
    best_owners, best_roots = {}, list(g.roots)
    if low > best:
        best = low
    for r in range(rounds):
        added = g.add_children(list(g.owners) if g.owners else g.roots)
        low, _ = C.Forest(g.st, g.roots, g.owners, g.head).lower()
        if low > best:
            best, best_owners, best_roots = low, dict(g.owners), list(g.roots)
        if added == 0:
            break
    return best, best_roots, best_owners


if __name__ == '__main__':
    extra = shared_factors()
    print('extra roots per fibre:',
          {f: len(v) for f, v in extra.items()}, flush=True)
    out = {}
    t0 = time.time()
    closed = []
    for key in sorted(cells, key=lambda k: tuple(map(int, k.split('_')))):
        c = cells[key]
        best, roots, owners = run_cell(key, extra)
        K = Cell(key, extra.get(int(c['f']), ())).k_eff()
        total = max(best, best * K, int(c['bound']))
        closed_flag = total > B
        out[key] = {'roots': roots,
                    'owners': [[int(q), int(z)] for q, z in owners.items()],
                    'low': str(best), 'low_bits': best.bit_length(),
                    'total_bits': total.bit_length(), 'closed': closed_flag}
        if closed_flag:
            closed.append(key)
    (HERE / 'Growth2.json').write_text(json.dumps(out, indent=0))
    print('Growth2: %d closed / %d  (%.1fs)' % (len(closed), len(out),
                                                time.time() - t0), flush=True)
    print(closed, flush=True)
    op = sorted(((B.bit_length() - v['total_bits'], k, v['total_bits'])
                 for k, v in out.items() if not v['closed']))
    print('nearest open:', [(k, b) for _, k, b in op[:14]], flush=True)
