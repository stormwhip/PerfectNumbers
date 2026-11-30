"""Targeted attack on the nearest open (19,30) cells.

For each cell:
  phase U: find new compelled primes by (a) ECM on the unfactored cofactor U
           of the exact D, and (b) ECM/factorint on the structural pieces:
           the shared fibre composite C_f (f=12,18) and the cyclotomic pieces
           Phi_d(q_f) of sig_odd(q_f,h).  Every discovered prime r with r | D
           becomes a new root with h = v_r(D).
  phase G: witness-driven forest growth (Compose.Forest); the residual
           factoriser uses trial division + ECM on small cofactors.
Bound = max(forest_low * K_eff, Euler-branch square-completion bound).

Discovery only; every node that enters a certificate is a deterministic prime
< 2^64 (checked with PrimeCheck.prime64).  Writes Target.json.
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
T, P, E = Lib.T, Lib.P, Lib.E
PIVOT = Lib.PIVOT
cells = json.loads((HERE / 'Cells.json').read_text())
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


def find_factors(n, budget=15.0, B1=2000, B2=20000, curves=20):
    """Certified primes < 2^64 dividing n (deterministic-verified)."""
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
    todo = [n]
    t0 = time.time()
    while todo and time.time() - t0 < budget:
        todo.sort(key=lambda x: x.bit_length())
        m = todo.pop(0)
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
        if g is None and time.time() - t0 < budget * 0.55:
            g = ecm_split(m, min(B1 * 5, 50000), min(B2 * 5, 500000),
                          max(4, curves // 2))
        if g:
            todo.append(g)
            todo.append(m // g)
    return found


def _prod(d):
    return prod(d)


_phi_cache = {}


def phi_int(q, n):
    """Exact Phi_n(q) for integer q."""
    key = (q, n)
    got = _phi_cache.get(key)
    if got is not None:
        return got
    num = q**n - 1
    for d in range(1, n):
        if n % d == 0:
            num //= phi_int(q, d)
    _phi_cache[key] = num
    return num


def structure_pieces(q, h, f):
    """Exact factors whose product is sig_odd(q,h) (times rows' small factors)."""
    out = []
    if f in (12, 18):
        out.append(('Cf', CF[f]))
    n = h + 1
    for d in range(2, n + 1):
        if n % d == 0:
            out.append(('Phi%d' % d, phi_int(q, d)))
    return out


def _cf():
    out = {}
    for f in (12, 18):
        s0 = C.State([(P, E), (T, f)])
        out[f] = s0.D // PIVOT[f]
    return out


CF = _cf()
CF_FOUND = {}
_sp = HERE / 'SharedEcm.json'
if _sp.exists():
    for _fstr, _d in json.loads(_sp.read_text()).items():
        CF_FOUND[int(_fstr)] = {int(p): 1 for p in _d}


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
        self.f = int(self.c['f'])

    def add_roots(self, found, added_ref):
        for q in found:
            q = int(q)
            if q in self.rowprimes or q in self.roots or q in self.owners:
                continue
            if self.st.D % q != 0:
                continue
            self.roots.append(q)
            self.h[q] = C.valuation(self.st.D, q)
            added_ref[0] += 1

    def add_structural_roots(self, budget=20.0):
        added = [0]
        # (a) direct ECM on U
        found = find_factors(self.U, budget=budget)
        self.add_roots(found, added)
        # (b) shared fibre composite C_f (cached once per fibre)
        if self.f in (12, 18):
            if self.f not in CF_FOUND:
                CF_FOUND[self.f] = find_factors(CF[self.f], budget=budget)
            self.add_roots(CF_FOUND[self.f], added)
        # (c) cyclotomic pieces of sig_odd(q,h)
        q = int(self.rows[2][0])
        h = int(self.rows[2][1])
        for name, piece in structure_pieces(q, h, self.f):
            if name == 'Cf':
                continue
            if piece == 1:
                continue
            bits = piece.bit_length()
            b = 8.0 if bits < 250 else (20.0 if bits < 500 else 45.0)
            found = find_factors(piece, budget=b)
            self.add_roots(found, added)
        return added[0]

    def factor_residual(self, Cc, budget=0.4):
        if Cc.bit_length() > 500:
            return {}
        return find_factors(Cc, budget=budget, B1=500, B2=5000, curves=8)

    def add_children(self, nodes, extra_options=1, round_budget=25.0):
        added = 0
        t0 = time.time()
        for z in nodes:
            if time.time() - t0 > round_budget:
                break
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
                U = self.st.X * self.st.D * _prod(self.owners)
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
        return C.Forest(self.st, self.roots, self.owners, self.head).lower()

    def k_eff(self):
        U = self.U
        if U == 1 or self.c['U_square']:
            return 1
        if self.c['fixed_euler'] or U % 4 == 3:
            return Lib.next_prime_above(int(self.c['sieve']))
        return 1

    def euler_bound(self):
        return int(self.c['bound'])


def run(key, u_budget=12.0, rounds=6, cell_budget=150.0, verbose=True):
    t0 = time.time()
    g = Cell(key)
    uadd = g.add_structural_roots(u_budget)
    best = g.euler_bound()
    best_low = None
    best_owners = {}
    low, _ = g.bound()
    val = low * g.k_eff()
    if val > best:
        best, best_low, best_owners = val, low, {}
    hist = []
    new_nodes = list(g.roots)
    for r in range(rounds):
        if time.time() - t0 > cell_budget:
            break
        before = len(g.owners)
        added = g.add_children(new_nodes, round_budget=25.0)
        low, _ = g.bound()
        val = low * g.k_eff()
        hist.append((len(g.roots) + len(g.owners), added, low.bit_length(), val.bit_length()))
        if val > best:
            best, best_low, best_owners = val, low, dict(g.owners)
        if verbose:
            print('   %s r%d roots=%d nodes=%d added=%d low=%d val=%d closed=%s (%.0fs)'
                  % (key, r, len(g.roots), len(g.roots) + len(g.owners), added,
                     low.bit_length(), val.bit_length(), best > B, time.time() - t0),
                  flush=True)
        if added == 0:
            break
        # only nodes discovered in this round are rescanned next round
        new_nodes = [q for q in g.owners if q not in set(new_nodes)][:before + added]
        new_nodes = list(g.owners)[before:]
    rec = {'key': key, 'u_added': uadd, 'roots': g.roots,
           'owners': [[int(q), int(z)] for q, z in best_owners.items()],
           'best': str(best), 'best_bits': best.bit_length(),
           'best_low': str(best_low) if best_low is not None else None,
           'k_eff': str(g.k_eff()), 'closed': best > B, 'hist': hist,
           'time': round(time.time() - t0, 1),
           'cf_found': {str(f): sorted(int(p) for p in v) for f, v in CF_FOUND.items()}}
    return rec


if __name__ == '__main__':
    keys = sys.argv[1:]
    if not keys:
        keys = ['18_90', '12_138', '18_92', '1_94', '18_74', '1_90', '18_102',
                '1_96', '1_86', '18_96', '18_77', '18_86', '12_136', '12_130']
    out = json.loads((HERE / 'Target.json').read_text()) if (HERE / 'Target.json').exists() else {}
    for key in keys:
        print('==', key, flush=True)
        try:
            rec = run(key)
        except Exception as exc:      # keep the batch alive; report the failure
            print('   FAIL', key, repr(exc), flush=True)
            continue
        print('   RESULT %s best_bits=%d closed=%s u_added=%d roots=%d nodes=%d (%.0fs)'
              % (key, rec['best_bits'], rec['closed'], rec['u_added'],
                 len(rec['roots']), len(rec['roots']) + len(rec['owners']),
                 rec['time']), flush=True)
        out[key] = rec
        (HERE / 'Target.json').write_text(json.dumps(out, indent=0))
    print('wrote Target.json', flush=True)
