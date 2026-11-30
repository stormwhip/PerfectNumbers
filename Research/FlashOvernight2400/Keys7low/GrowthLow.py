"""Discovery-side growth engine for root-7 low-key exact cells.

Same integer semantics as the frozen Nov25/Compose Forest recurrence (FF is an incremental
clone; acceptance always re-runs the frozen kernel).  New owner primes are exact prime
factors of actual sigma cofactors encountered on the binding witness path; every one is
either <2^64 (deterministic) or carries an ECPP chain replayed down to 64 bits.

Run (single cell, discovery):
  python -I -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys7low/GrowthLow.py 24 82 96 40 160
    args: key-e  first-value  head  steps  ecpp_limit
"""
import json
import sys
import time
import subprocess
from functools import lru_cache
from math import gcd, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = Path(r'E:\PerfectNumbers\Research')
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(R / 'Session20261126'))
from PivotCheck import C, B, exact_leaf   # noqa: E402
from Bank7low import bank, Book           # noqa: E402

LOG10_2 = 0.3010299956639812


def digits(n):
    return int((n.bit_length() - 1) * LOG10_2)


@lru_cache(maxsize=200000)
def sigma_int(z, f):
    return (z ** (f + 1) - 1) // (z - 1)


def sigma_odd(z, f):
    return sigma_int(z, f) // (2 if f % 2 else 1)


def valuation(x, p):
    v = 0
    while x % p == 0:
        x //= p
        v += 1
    return v


@lru_cache(maxsize=1)
def sieve(limit=10 ** 6):
    sv = bytearray([1]) * limit
    sv[0:2] = b'\x00\x00'
    i = 2
    while i * i < limit:
        if sv[i]:
            sv[i * i::i] = bytearray(len(sv[i * i::i]))
        i += 1
    return [i for i in range(3, limit, 2) if sv[i]]


PS = sieve()


def trial_factor(n):
    fac = {}
    u = n
    for p in PS:
        if p * p > u:
            break
        if u % p == 0:
            c = 0
            while u % p == 0:
                u //= p
                c += 1
            fac[p] = c
    return fac, u


def is_probable_prime(n):
    import sympy
    return bool(sympy.isprime(n)) and n > 2


_ECMFAIL = []


def ecm_factor(n, B1=20000, B2=200000, curves=40):
    import sympy
    try:
        res = sympy.ntheory.ecm(n, B1=B1, B2=B2, max_curve=curves)
        for f in res:
            f = int(f)
            if 1 < f < n and n % f == 0:
                return f
    except Exception as ex:
        _ECMFAIL.append((n.bit_length(), type(ex).__name__))
    return None


def ecpp_chain(n, timeout=240):
    """Generate an ECPP chain for prime n via subprocess worker."""
    t0 = time.time()
    try:
        p = subprocess.run([sys.executable, str(HERE / 'EcppWorkerLow.py'), str(n)],
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None
    if p.returncode != 0:
        return None
    for line in p.stdout.splitlines():
        if line.startswith('{'):
            return json.loads(line)['rows']
    return None


def split_factor(n, budget, ecpp_limit, certs, log):
    """Partially factor n within a wall-clock budget.

    Returns (usable_primes, leftover_list).  'usable' primes are <2^64 or carry a fresh ECPP
    chain appended to certs; probable primes above ecpp_limit are left over (charged as one
    anonymous block by the forest).
    """
    t0 = time.time()
    usable = []
    leftovers = []
    fac, rem = trial_factor(n)
    usable.extend(fac)
    queue = [rem] if rem > 1 else []
    while queue:
        u = queue.pop()
        if u == 1:
            continue
        if time.time() - t0 > budget:
            leftovers.append(u)
            continue
        if u < 2 ** 64:
            if is_probable_prime(u):
                usable.append(u)
            else:
                f = ecm_factor(u, B1=20000, B2=200000, curves=60)
                if f:
                    queue.extend((u // f, f))
                    log.append(('ecm64', u.bit_length()))
                else:
                    leftovers.append(u)
            continue
        if is_probable_prime(u):
            if u.bit_length() <= ecpp_limit:
                rows = ecpp_chain(u)
                if rows:
                    t = u
                    for row in rows:
                        t = C.pc.level(*row)
                    assert C.pc.prime64(t)
                    certs[str(u)] = rows
                    usable.append(u)
                    log.append(('ecpp', u.bit_length()))
                else:
                    leftovers.append(u)
                    log.append(('ecpp-fail', u.bit_length()))
            else:
                leftovers.append(u)
                log.append(('big-prime', u.bit_length()))
            continue
        if u.bit_length() <= 180:
            f = ecm_factor(u, B1=50000, B2=500000, curves=120)
        elif u.bit_length() <= 320:
            f = ecm_factor(u, B1=200000, B2=2000000, curves=150)
        else:
            f = ecm_factor(u, B1=100000, B2=1000000, curves=40)
        if f:
            queue.extend((u // f, f))
            log.append(('ecm', u.bit_length(), f.bit_length()))
        else:
            leftovers.append(u)
            log.append(('hard', u.bit_length()))
    return usable, leftovers


class FF:
    """Incremental Compose.Forest.lower() clone (discovery only)."""

    def __init__(self, state, roots, owners, head, record=False):
        s = self.s = state
        self.roots = tuple(roots)
        self.owners = dict(owners)
        self.head = head
        self.log = {} if record else None
        self.V = set(roots) | set(self.owners)
        self.c = {q: max(1, valuation(s.D, q), s.lo.get(q, 0)) for q in roots}
        self.base = s.base // prod(q ** valuation(s.D, q) for q in roots)
        self.kids = {q: [] for q in self.V}
        for q, z in self.owners.items():
            self.kids[z].append(q)
        self.U = s.X * s.D * prod(self.owners) * prod(set(s.present) - set(s.rows))
        self.U2 = {q: prod(self.kids[q]) for q in self.V}
        self.cache = {}
        self.memo = {}

    def add_owner(self, q, parent):
        if q in self.owners or q in self.V:
            return False
        self.owners[q] = parent
        self.V.add(q)
        self.kids.setdefault(parent, []).append(q)
        self.kids[q] = []
        self.U *= q
        self.U2[parent] = self.U2.get(parent, 1) * q
        self.U2[q] = 1
        for key, (size, Cv) in list(self.cache.items()):
            if Cv % q == 0:
                while Cv % q == 0:
                    Cv //= q
                self.cache[key] = (size, Cv)
        self.memo.clear()
        return True

    def entry(self, z, f):
        key = (z, f)
        got = self.cache.get(key)
        if got is not None:
            return got
        size = z ** f
        Cv = sigma_odd(z, f)
        while (g := gcd(Cv, self.U)) > 1:
            Cv //= g
        self.cache[key] = (size, Cv)
        return size, Cv

    def permitted(self, z, f):
        bad = self.s.bad
        return all((f + 1) % b if z % b == 1 else pow(z, f + 1, b) != 1 for b in bad)

    def euler(self, z):
        return z % 4 == 1 and all((z + 1) % b for b in self.s.bad)

    def node(self, z, h, m):
        key = (z, h, m)
        if key in self.memo:
            return self.memo[key]
        if m == 1:
            ms = ((0, False),) if self.s.fixed_euler else ((3, False), (2, True))
            result = min((self.node(z, h, k), k) for k, sp in ms if not sp or self.euler(z))
            self.memo[key] = result[0]
            if self.log is not None:
                self.log[key] = result[1]
            return result[0]
        sp = m == 2
        step = 4 if sp else 2
        f = h + ((1 - h) % 4 if sp else h % 2)
        best = B + 1
        choice = None
        count = 0
        while count < self.head:
            size, Cv = self.entry(z, f)
            if size >= best:
                break
            if self.permitted(z, f):
                count += 1
                S = sigma_odd(z, f)
                value = size * Cv
                active = []
                marked = None
                live = gcd(S, self.U2[z])
                for q in (self.kids[z] if live > 1 else ()):
                    if live % q:
                        continue
                    a = valuation(S, q)
                    full = self.node(q, a, 0)
                    value *= full
                    active.append((q, a))
                    if m == 3:
                        r = full - self.node(q, a, 1)
                        if r > 0 and marked is None:
                            marked = (q, a, full, r)
                        elif r > 0 and r * marked[2] > marked[3] * full:
                            marked = (q, a, full, r)
                if marked is not None:
                    value = value // marked[2] * (marked[2] - marked[3])
                if value < best:
                    best = value
                    choice = (f, Cv, active, marked)
            f += step
        size, Cv = self.entry(z, f)
        if size < best:
            best = size
            choice = (f, 0, [], None)
        self.memo[key] = best
        if self.log is not None:
            self.log[key] = choice
        return best

    def witness(self, marked):
        def walk(z, c, m):
            if m == 1:
                m = self.log[(z, c, 1)]
            f, Cv, active, margin = self.log[(z, c, m)]
            yield z, f, Cv
            for q, h in active:
                yield from walk(q, h, 1 if margin and q == margin[0] else 0)
        for z, h in self.c.items():
            yield from walk(z, h, 1 if z == marked else 0)

    def lower(self):
        self.memo.clear()
        vals = [self.node(z, h, 0) for z, h in self.c.items()]
        w = self.base * prod(vals)
        b = w
        mark = None
        if not self.s.fixed_euler:
            for (z, h), c in zip(self.c.items(), vals):
                v = w // c * self.node(z, h, 1)
                if v < b:
                    b = v
                    mark = z
        return b, mark


def check_prime(book, q):
    try:
        return book.prime(q)
    except Exception:
        return False


def discover_roots(s, book, budget=25.0, ecpp_limit=160):
    """All provable prime factors of s.D that we can afford (roots must divide D)."""
    fixed = set(s.rows) | set(s.bad)
    roots = set()
    bk = bank()
    for p in bk['primes']:
        if p not in fixed and s.D % p == 0 and check_prime(book, p):
            roots.add(p)
    fac, rem = trial_factor(s.D)
    roots.update(fac)
    log = []
    certs = {}
    if rem > 1:
        usable, leftovers = split_factor(rem, budget, ecpp_limit, certs, log)
        for q in usable:
            if q not in fixed and s.D % q == 0:
                roots.add(q)
    return sorted(roots), certs, log, leftovers if rem > 1 else ([], rem)


def attach_from_cofactor(ff, fixed, z, Cv, ecpp_limit, certs, added, log, budget=20.0):
    usable, leftovers = split_factor(Cv, budget, ecpp_limit, certs, log)
    n = 0
    for q in usable:
        if q in fixed or q in ff.V:
            continue
        try:
            ok = ff.s.D % q != 0
        except Exception:
            ok = False
        if not ok:
            continue
        if ff.add_owner(q, z):
            added.append([q, z])
            n += 1
    return n


def grow(P, head=96, steps=40, ecpp_limit=160, step_budget=25.0, root_budget=25.0,
         seed=None, verbose=True, tag=None):
    """Grow a forest from the exact prefix P.  seed=(roots,owners) optionally starts from a
    transplanted forest.  Returns dict with bound, forest data and certificates."""
    s = C.State(P)
    assert not s.conflict
    fixed = set(s.rows) | set(s.bad)
    bk = bank()
    book = Book(bk['ecpp'], bk['pock'])
    added, certs, log = [], {}, []
    if seed is None:
        roots, newcerts, rlog, leftovers = discover_roots(s, book, root_budget, ecpp_limit)
        certs.update(newcerts)
        log.append(('roots', len(roots), rlog[:4]))
        owners = {}
    else:
        roots, owners = seed
        roots = list(roots)
        owners = dict(owners)
        # strip seed edges that reference uncertified primes
        owners = {q: z for q, z in owners.items()
                  if check_prime(book, q) and check_prime(book, z)
                  and q not in fixed and z not in fixed}
        roots = [q for q in roots if check_prime(book, q) and q not in fixed]
    for q in roots:
        assert s.D % q == 0
    ff = FF(s, roots, owners, head, record=True)
    hist = []
    stalled = False
    for step in range(steps):
        lb, mark = ff.lower()
        hist.append(digits(lb))
        if verbose:
            print('[%s] step %d digits=%d owners=%d certs=%d' %
                  (tag or P, step, digits(lb), len(ff.owners), len(certs)), flush=True)
        if lb > B:
            break
        nodes = list(ff.witness(mark))
        n = 0
        for z, f, Cv in sorted(nodes, key=lambda t: t[2].bit_length()):
            if Cv <= 1:
                continue
            n += attach_from_cofactor(ff, fixed, z, Cv, ecpp_limit, certs, added, log,
                                      budget=step_budget)
        if verbose:
            print('   attached=%d log_tail=%s' % (n, log[-3:]), flush=True)
        if n == 0:
            stalled = True
            break
    lb, mark = ff.lower()
    out = dict(tag=tag, P=[[int(p), int(e)] for p, e in P], head=head,
               roots=[int(q) for q in roots], owners=[[int(q), int(z)] for q, z in ff.owners.items()],
               ecpp=certs, bound_digits=digits(lb), bound_bits=lb.bit_length(),
               win=lb > B, hist=hist, stalled=stalled, added=len(added))
    return out


def full_check(out, verbose=True):
    """Acceptance-style replay with the frozen kernel + exact_leaf."""
    P = [tuple(x) for x in out['P']]
    s = C.State(P)
    assert not s.conflict
    bk = bank()
    ecpp = dict(bk['ecpp'])
    ecpp.update(out['ecpp'])
    book = Book(ecpp, bk['pock'])
    roots = out['roots']
    owners = [tuple(e) for e in out['owners']]
    C.validate_forest(s, roots, owners, out['head'], book.prime)
    a = C.Forest(s, roots, owners, out['head']).lower()[0]
    b = exact_leaf(P, roots, owners, out['head'])
    if verbose:
        print('FULL_CHECK %s compose=10^%d leaf=10^%d win=%s' %
              (out.get('tag'), digits(a), digits(b), min(a, b) > B), flush=True)
    return a, b


if __name__ == '__main__':
    assert __debug__
    e = int(sys.argv[1])
    f = int(sys.argv[2])
    head = int(sys.argv[3]) if len(sys.argv) > 3 else 96
    steps = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    elim = int(sys.argv[5]) if len(sys.argv) > 5 else 160
    pivot = {24: 31280679788951, 16: 2767631689, 4: 2801, 6: 4733, 10: 293459}[e]
    P = [(7, e), (pivot, f)]
    t0 = time.time()
    out = grow(P, head=head, steps=steps, ecpp_limit=elim, tag='%d,%d' % (e, f))
    print('GROW', 'win' if out['win'] else 'open', 'digits', out['bound_digits'],
          'secs', round(time.time() - t0, 1), flush=True)
    if out['win']:
        a, b = full_check(out)
        if min(a, b) > B:
            nm = 'grow_%d_%d.json' % (e, f)
            (HERE / nm).write_text(json.dumps(out, separators=(',', ':')))
            print('SAVED', nm, flush=True)
