"""Discovery-side forest growth engine for root-13 first-pivot fibers.

Frozen baseline modules only for the proof recurrence (Coverage/PivotCheck/
Compose).  sympy and the read-only WSL factor bank are discovery aids; nothing
here is acceptance evidence.  Writes only under Keys13/.
"""
import argparse
import gzip
import json
import sys
import time
from functools import cache
from hashlib import sha256
from math import gcd, isqrt
from pathlib import Path

H = Path(__file__).resolve().parent
ROOT = H.parents[2]
R = ROOT / 'Research'
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/ElevenThirteen'),
                str(R / 'Session20261126'),
                str(R / 'AstraFinalAfternoon2400/OvernightEvidenceAudit/Bank')]
from Coverage import FACTORS, PIVOTS, ORDER, B, domain, prime64, prime, POCK  # noqa: E402
from PivotCheck import C, exact_leaf, floor10  # noqa: E402
import sympy  # noqa: E402

ECPP_DIR = R / 'NightOrder/ECPP'
MY_ECPP = H / 'ecpp'
BANK_IDX = r'\\wsl$\Ubuntu\home\storm\opn\facts.idx'
BANK_DAT = r'\\wsl$\Ubuntu\home\storm\opn\facts.dat'
_BANK = None


def bank():
    global _BANK
    if _BANK is None:
        from BankQuery import Bank
        _BANK = Bank(BANK_IDX, BANK_DAT)
    return _BANK


@cache
def bank_factors(base, d):
    try:
        return tuple(bank().lookup(f'{base} {d}'))
    except Exception:
        return ()


@cache
def divisors(n):
    out = []
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            out.append(d)
            if d != n // d:
                out.append(n // d)
    return tuple(sorted(out))


@cache
def cyc(base, d):
    x = base**d - 1
    for e in divisors(d):
        if e < d:
            x //= cyc(base, e)
    return x


@cache
def primes_upto(limit):
    bs = bytearray([1]) * (limit + 1)
    bs[0:2] = b'\x00\x00'
    for i in range(2, isqrt(limit) + 1):
        if bs[i]:
            bs[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
    return tuple(i for i in range(2, limit + 1) if bs[i])


def trial_strip(n, limit):
    """Trial-divide n by primes <= limit; return (dict, cofactor)."""
    out = {}
    for p in primes_upto(limit):
        if n % p == 0:
            d = 0
            while n % p == 0:
                n //= p
                d += 1
            out[p] = d
            if n == 1:
                break
    return out, n


def factor_block(n, trial_limit, small_bits, max_bits):
    """Partial factorization: trial, then sympy for small cofactor, plus a
    primality check on the remaining cofactor.  Returns (dict, rest)."""
    if n == 1:
        return {}, 1
    fac, rest = trial_strip(n, trial_limit)
    if rest == 1:
        return fac, 1
    if rest < 2**64:
        if prime64(rest):
            fac[rest] = fac.get(rest, 0) + 1
            return fac, 1
    elif rest.bit_length() <= small_bits:
        try:
            got = sympy.factorint(rest)
            ok = True
            for p, e in got.items():
                p = int(p)
                if p > 2 and sympy.isprime(p):
                    fac[p] = fac.get(p, 0) + e
                else:
                    ok = False
            if ok:
                return fac, 1
        except Exception:
            pass
    if rest.bit_length() <= max_bits and sympy.isprime(rest):
        fac[rest] = fac.get(rest, 0) + 1
        return fac, 1
    return fac, rest


def proof_kind(z):
    if z < 2**64:
        return 'mr' if prime64(z) else None
    if z in POCK:
        return 'pock'
    try:
        from SupplementalPrimes import CERT
        if z in CERT:
            return 'sup'
    except Exception:
        pass
    key = sha256(str(z).encode()).hexdigest()[:24]
    if (ECPP_DIR / (key + '.json.gz')).exists():
        return 'ecpp'
    if (MY_ECPP / (key + '.json.gz')).exists():
        return 'myecpp'
    return None


@cache
def block_candidates(base, d, trial_limit, small_bits):
    """Certifiable prime divisors of cyclotomic block Phi_d(base)."""
    if d == 1:
        return ()
    blk = cyc(base, d)
    if blk.bit_length() > 40000:
        return ()
    out = set()
    for z in bank_factors(base, d):
        if z > 2 and blk % z == 0 and sympy.isprime(z):
            out.add(z)
    fac, rest = factor_block(blk, trial_limit, small_bits, 512)
    out.update(z for z in fac if z > 2)
    if rest > 1 and proof_kind(rest):
        out.add(rest)
    return tuple(sorted(out))


def sigma_candidates(z, f, trial_limit=10**6, small_bits=100):
    """Known prime divisors of sigma(z^f) (discovery aid)."""
    out = set()
    for d in divisors(f + 1):
        if d == 1:
            continue
        for q in block_candidates(z, d, trial_limit, small_bits):
            out.add(q)
    return out


@cache
def permitted_qf(q, f, bad):
    return all((f + 1) % b if q % b == 1 else pow(q, f + 1, b) != 1 for b in bad)


class Cell:
    """One first-pivot fiber (p,e,q,f) with a growing owner forest."""

    def __init__(self, p, e, f, head=12, root_trial=10**7):
        self.p, self.e, self.f = p, e, f
        self.q = PIVOTS[p, e]
        self.head = head
        self.root_trial = root_trial
        self.s = C.State([(p, e), (self.q, f)])
        assert not self.s.conflict
        self.bad = self.s.bad
        self.rows = self.s.rows
        self.roots = {}
        self.owners = {}
        self.h = {}
        self.Up = 1
        self.best = 0
        self.best_row = None
        self.history = []

    def U(self):
        return self.s.X * self.s.D * self.Up

    def init_roots(self):
        D = self.s.D
        cand = set()
        for d in divisors(self.f + 1):
            if d == 1:
                continue
            cand.update(block_candidates(self.q, d, self.root_trial, 130))
        for z in sorted(cand):
            if z < 3 or z in self.rows or z in self.bad:
                continue
            if D % z:
                continue
            if proof_kind(z) is None:
                continue
            h = C.valuation(D, z)
            self.roots[z] = h
            self.h[z] = h
        return len(self.roots)

    def _add_owner(self, q, z, a):
        self.owners[q] = z
        self.h[q] = a
        self.Up *= q

    def grow(self, rounds=8, node_cap=900, trial_limit=10**6, small_bits=100):
        frontier = list(self.roots)
        for _ in range(rounds):
            added = 0
            newnodes = []
            for z in frontier:
                h = self.h[z]
                for f, kind in self.options(z, h):
                    S = C.sig_odd(z, f)
                    if S.bit_length() > 40000:
                        continue
                    for cand in sigma_candidates(z, f, trial_limit, small_bits):
                        if cand in self.s.rows or cand in self.bad:
                            continue
                        if cand in self.roots or cand in self.owners:
                            continue
                        if self.s.D % cand == 0:
                            continue
                        a = C.valuation(S, cand)
                        if a < 1:
                            continue
                        if proof_kind(cand) is None:
                            continue
                        self._add_owner(cand, z, a)
                        newnodes.append(cand)
                        added += 1
                        if len(self.owners) >= node_cap:
                            break
                    if len(self.owners) >= node_cap:
                        break
                if len(self.owners) >= node_cap:
                    break
            low = self.bound()
            self.history.append(low.bit_length())
            if low > self.best:
                self.best = low
                self.best_row = self.row()
            if added == 0:
                break
            frontier = newnodes
        return self.best

    def best_with_head(self, heads):
        best = self.best
        best_row = self.best_row
        for hd in heads:
            fo = C.Forest(self.s, tuple(self.roots), dict(self.owners), hd)
            low = fo.lower()[0]
            if low > best:
                best = low
                row = dict(self.row())
                row['head'] = hd
                best_row = row
        return best, best_row

    def options(self, z, h):
        out = []
        f = h + h % 2
        n = 0
        while n < 4:
            if permitted_qf(z, f, self.bad):
                out.append((f, 0))
                break
            f += 2
            n += 1
        if not self.s.fixed_euler and z % 4 == 1:
            fe = h + ((1 - h) % 4)
            n = 0
            while n < 4:
                if (permitted_qf(z, fe, self.bad)
                        and all((z + 1) % b for b in self.bad)):
                    if (fe, 1) not in out:
                        out.append((fe, 1))
                    break
                fe += 4
                n += 1
        return out

    def bound(self, head=None):
        hd = self.head if head is None else head
        fo = C.Forest(self.s, tuple(self.roots), dict(self.owners), hd)
        low, mark = fo.lower()
        return low

    def row(self):
        return {'roots': sorted(self.roots),
                'owners': [[q, z] for q, z in sorted(self.owners.items())],
                'head': self.head}

    def certs(self):
        import gzip
        book = {}
        for z in list(self.roots) + list(self.owners):
            if z < 2**64:
                continue
            key = sha256(str(z).encode()).hexdigest()[:24]
            if str(z) in book:
                continue
            for d in (ECPP_DIR, MY_ECPP):
                path = d / (key + '.json.gz')
                if path.exists():
                    book[str(z)] = json.loads(gzip.decompress(path.read_bytes()))
                    break
        return book


def prime_fn(book):
    from functools import cache

    @cache
    def ok(z):
        if z < 2**64:
            return prime64(z)
        if str(z) in book:
            t = z
            for a in book[str(z)]:
                if a[0] != t:
                    return False
                t = C.pc.level(*a)
            return prime64(t)
        if z in POCK:
            return prime(z)
        try:
            from SupplementalPrimes import CERT
            if z in CERT:
                from SupplementalPrimes import prime_extra
                return prime_extra(z)
        except Exception:
            pass
        return False
    return ok


def check_cell(p, e, f, head=12, rounds=8, node_cap=900, root_trial=10**7,
               trial_limit=10**6, small_bits=100, verbose=True,
               heads=(12, 20, 32, 48, 75)):
    t0 = time.time()
    cell = Cell(p, e, f, head=head, root_trial=root_trial)
    nr = cell.init_roots()
    low0 = cell.bound()
    cell.best = low0
    cell.best_row = cell.row()
    cell.history = [low0.bit_length()]
    cell.grow(rounds=rounds, node_cap=node_cap,
              trial_limit=trial_limit, small_bits=small_bits)
    low, row = cell.best_with_head(heads)
    closed = low > B
    rec = {'key': f'{p}:{e}', 'f': f, 'roots': len(cell.roots),
           'nodes': len(cell.roots) + len(cell.owners),
           'root_bits': sum(z.bit_length() for z in cell.roots),
           'low0_bits': low0.bit_length(), 'low_bits': low.bit_length(),
           'gap_bits': max(0, B.bit_length() - low.bit_length()),
           'closed': closed, 'history': cell.history,
           'time': round(time.time() - t0, 2)}
    if closed:
        rs = row['roots']
        ow = [tuple(x) for x in row['owners']]
        ex = exact_leaf([(p, e), (PIVOTS[p, e], f)], rs, ow, row['head'])
        rec['exact_bits'] = ex.bit_length()
        pf = prime_fn(cell.certs())
        try:
            C.validate_forest(cell.s, rs, ow, row['head'], pf)
            rec['validate'] = True
        except Exception as err:
            rec['validate'] = repr(err)
        rec['closed'] = bool(closed and ex > B and rec['validate'] is True)
        rec['row'] = row
        rec['ecpp'] = cell.certs()
    if verbose:
        slim = {k: v for k, v in rec.items() if k not in ('row', 'ecpp')}
        print(json.dumps(slim), flush=True)
    return rec, cell


class Lift(Cell):
    """Witness-guided greedy lifting of the minimal branch of the forest."""

    def lower_witness(self):
        fo = C.Forest(self.s, tuple(self.roots), dict(self.owners),
                      self.head, record=True)
        low, mark = fo.lower()
        return low, list(fo.witness(mark)), fo

    def lift(self, iters=400, node_cap=700, trial_limit=10**6,
             small_bits=100, verbose=False):
        self.best = self.bound()
        self.best_row = self.row()
        last = -1
        for it in range(iters):
            low, wits, fo = self.lower_witness()
            if low > self.best:
                self.best = low
                self.best_row = self.row()
            if low > B:
                break
            if low.bit_length() == last:
                pass
            last = low.bit_length()
            added = 0
            for z, f, Cres in wits:
                if len(self.owners) >= node_cap:
                    break
                S = C.sig_odd(z, f)
                if S.bit_length() > 40000:
                    continue
                cands = self._lift_candidates(z, f, S, trial_limit, small_bits)
                for cand in cands:
                    if len(self.owners) >= node_cap:
                        break
                    a = C.valuation(S, cand)
                    if a < 1:
                        continue
                    self._add_owner(cand, z, a)
                    added += 1
            if added == 0:
                break
            if verbose and it % 20 == 0:
                print('lift', it, 'low', low.bit_length(), 'nodes',
                      len(self.roots) + len(self.owners), 'wit', len(wits),
                      flush=True)
        return self.best

    def blocked_candidates(self, trial_limit, small_bits):
        """Candidates on the current witness tree that pass all filters except
        primality-certification."""
        low, wits, fo = self.lower_witness()
        U = self.U()
        blocked = set()
        total = set()
        for z, f, Cres in wits:
            S = C.sig_odd(z, f)
            if S.bit_length() > 40000:
                continue
            for cand in sigma_candidates(z, f, trial_limit, small_bits):
                if cand in self.s.rows or cand in self.bad:
                    continue
                if cand in self.roots or cand in self.owners:
                    continue
                if self.s.D % cand == 0 or U % cand == 0:
                    continue
                total.add(cand)
                if proof_kind(cand) is None:
                    blocked.add(cand)
        return blocked, total

    def _lift_candidates(self, z, f, S, trial_limit, small_bits):
        U = self.U()
        out = []
        for cand in sigma_candidates(z, f, trial_limit, small_bits):
            if cand in self.s.rows or cand in self.bad:
                continue
            if cand in self.roots or cand in self.owners:
                continue
            if self.s.D % cand == 0:
                continue
            if U % cand == 0:
                continue
            if proof_kind(cand) is None:
                continue
            out.append(cand)
        return out


def certify_candidates(cands, max_bits=320, budget=240.0, verbose=True):
    """Generate ECPP chains for discovery candidates lacking one."""
    if not cands:
        return 0
    for d in (str(R / 'AstraFinalAfternoon2400/Overnight31Two'),):
        if d not in sys.path:
            sys.path.insert(0, d)
    from EcppGen import make_chain
    MY_ECPP.mkdir(exist_ok=True)
    ok = 0
    t0 = time.time()
    for z in sorted(cands, key=lambda z: z.bit_length()):
        if time.time() - t0 > budget:
            break
        if z.bit_length() > max_bits:
            continue
        rows = make_chain(z, maxdepth=40, limit=10**6)
        if rows is None:
            continue
        key = sha256(str(z).encode()).hexdigest()[:24]
        (MY_ECPP / (key + '.json.gz')).write_bytes(
            gzip.compress(json.dumps(rows, separators=(',', ':')).encode(),
                          mtime=0))
        ok += 1
        if verbose:
            print('  cert', z.bit_length(), 'bits depth', len(rows),
                  round(time.time() - t0, 2), flush=True)
    return ok


def check_lift(p, e, f, head=24, iters=500, node_cap=900, root_trial=10**7,
               trial_limit=10**6, small_bits=100, verbose=True,
               heads=(24, 32, 48, 60), cert_rounds=3, cert_budget=180.0):
    t0 = time.time()
    cell = Lift(p, e, f, head=head, root_trial=root_trial)
    cell.init_roots()
    low0 = cell.bound()
    for cr in range(cert_rounds):
        cell.lift(iters=iters, node_cap=node_cap, trial_limit=trial_limit,
                  small_bits=small_bits)
        low = cell.best if cell.best > cell.bound() else cell.bound()
        if low > B:
            break
        blocked, _ = cell.blocked_candidates(trial_limit, small_bits)
        if not blocked:
            break
        made = certify_candidates(blocked, budget=cert_budget, verbose=verbose)
        if made == 0:
            break
        if verbose:
            print('  cert round', cr, 'made', made, 'blocked', len(blocked),
                  flush=True)
    low, row = cell.best_with_head(heads)
    if row is None:
        row = cell.row()
    closed = low > B
    rec = {'key': f'{p}:{e}', 'f': f, 'roots': len(cell.roots),
           'nodes': len(cell.roots) + len(cell.owners),
           'root_bits': sum(z.bit_length() for z in cell.roots),
           'low0_bits': low0.bit_length(), 'low_bits': low.bit_length(),
           'gap_bits': max(0, B.bit_length() - low.bit_length()),
           'closed': closed, 'time': round(time.time() - t0, 2)}
    if closed:
        rs = row['roots']
        ow = [tuple(x) for x in row['owners']]
        ex = exact_leaf([(p, e), (PIVOTS[p, e], f)], rs, ow, row['head'])
        rec['exact_bits'] = ex.bit_length()
        pf = prime_fn(cell.certs())
        try:
            C.validate_forest(cell.s, rs, ow, row['head'], pf)
            rec['validate'] = True
        except Exception as err:
            rec['validate'] = repr(err)
        rec['closed'] = bool(closed and ex > B and rec['validate'] is True)
        rec['row'] = row
        rec['ecpp'] = cell.certs()
    if verbose:
        slim = {k: v for k, v in rec.items() if k not in ('row', 'ecpp')}
        print(json.dumps(slim), flush=True)
    return rec, cell


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--key', default='13:6')
    ap.add_argument('--fs', default='')
    ap.add_argument('--head', type=int, default=24)
    ap.add_argument('--rounds', type=int, default=8)
    ap.add_argument('--iters', type=int, default=400)
    ap.add_argument('--nodes', type=int, default=700)
    ap.add_argument('--trial', type=int, default=10**6)
    ap.add_argument('--small-bits', type=int, default=100)
    ap.add_argument('--mode', default='lift')
    ap.add_argument('--open-only', action='store_true')
    ap.add_argument('--cert-rounds', type=int, default=3)
    ap.add_argument('--cert-budget', type=float, default=120.0)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    p, e = map(int, a.key.split(':'))
    fs = [int(x) for x in a.fs.split(',')] if a.fs else list(domain(p, e)[0])
    if a.open_only and not a.fs:
        res = json.loads((H / 'Residual13.json').read_bytes())['keys'][a.key]
        keep = set(res['open']) - ({124, 150} if a.key == '13:6' else set())
        fs = [f for f in fs if f in keep]
    out = {}
    for f in fs:
        if a.mode == 'lift':
            rec, cell = check_lift(p, e, f, head=a.head, iters=a.iters,
                                   node_cap=a.nodes, trial_limit=a.trial,
                                   small_bits=a.small_bits,
                                   cert_rounds=a.cert_rounds,
                                   cert_budget=a.cert_budget)
        else:
            rec, cell = check_cell(p, e, f, head=a.head, rounds=a.rounds,
                                   node_cap=a.nodes, trial_limit=a.trial,
                                   small_bits=a.small_bits)
        out[f] = rec
    if a.out:
        (H / a.out).write_text(json.dumps(out), encoding='utf8')
