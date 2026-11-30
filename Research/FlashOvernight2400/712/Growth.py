"""Grow a fresh (7,12) owner forest from the exact forced divisors of D.

Discovery-grade fast forest (same integer semantics as Compose.Forest; acceptance always
re-runs the frozen Compose kernel). New owner primes are exact prime factors of actual
sigma cofactors; they are used only if deterministically prime (<2^64) or ECPP-certified.
"""
import sys, json, math, time
from functools import lru_cache
from math import gcd, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from K712 import *

B = 10 ** 2400
LOG10_2 = 0.3010299956639812


def digits(n):
    return int((n.bit_length() - 1) * LOG10_2)


@lru_cache(maxsize=500000)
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


class FF:
    """Incremental Compose.Forest.lower() clone (discovery only)."""

    def __init__(self, state, roots, owners, head, record=False):
        s = self.s = state
        self.roots = tuple(roots)
        self.owners = dict(owners)
        self.head = head
        self.log = {} if record else None
        self.V = set(roots) | set(self.owners)
        self.c = {q: max(1, valuation(s.D, q)) for q in roots}
        self.base = s.base // prod(q ** valuation(s.D, q) for q in roots)
        self.kids = {q: [] for q in self.V}
        for q, z in self.owners.items():
            self.kids[z].append(q)
        self.U = s.X * s.D * prod(self.owners)
        self.U2 = {q: prod(self.kids[q]) for q in self.V}
        self.cache = {}
        self.memo = {}

    def add_owner(self, q, parent):
        if q in self.owners:
            return False
        self.owners[q] = parent
        self.V.add(q)
        self.kids.setdefault(parent, []).append(q)
        self.kids[q] = []
        self.U *= q
        self.U2[parent] = self.U2.get(parent, 1) * q
        self.U2[q] = 1
        for key, (size, C) in list(self.cache.items()):
            if C % q == 0:
                while C % q == 0:
                    C //= q
                self.cache[key] = (size, C)
        self.memo.clear()
        return True

    def entry(self, z, f):
        key = (z, f)
        got = self.cache.get(key)
        if got is not None:
            return got
        size = z ** f
        C = sigma_odd(z, f)
        while (g := gcd(C, self.U)) > 1:
            C //= g
        self.cache[key] = (size, C)
        return size, C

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


# ---------------- prime discovery ----------------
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


@lru_cache(maxsize=1)
def universe_primes():
    P, ecpp, edges = build_bank()
    from Local import universe
    ps, _adj, _ck = universe()
    return P | ps


def discover_roots(D, fixed):
    roots = set()
    for p in universe_primes():
        if p not in fixed and D % p == 0:
            roots.add(p)
    u = D
    for p in sieve():
        if u % p == 0:
            roots.add(p)
            while u % p == 0:
                u //= p
    return sorted(roots)


def trial_factor(n):
    fac = {}
    u = n
    for p in sieve():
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


def ecm_factor(n, B1=20000, B2=200000, curves=40):
    """Discovery-side ECM; returns a proper factor or None."""
    import sympy.ntheory
    f_ecm = sympy.ntheory.ecm
    try:
        res = f_ecm(n, B1=B1, B2=B2, max_curve=curves)
        for f in res:
            f = int(f)
            if 1 < f < n and n % f == 0:
                return f
    except Exception as ex:
        ECMPROB.append((n.bit_length(), type(ex).__name__, str(ex)[:60]))
        return None
    return None


ECMPROB = []
HARD = {}


def factor_all(C, ecpp_limit, certs, log, time_budget=20.0):
    """Recursively split C into usable primes. Returns (list_of_usable_primes, leftover_list)."""
    import time
    import sympy
    usable = []
    leftovers = []
    t0 = time.time()
    fac, rem = trial_factor(C)
    usable.extend(q for q in fac if prime_checker()(q))
    queue = [rem] if rem > 1 else []
    while queue:
        u = queue.pop()
        if u == 1:
            continue
        bits = u.bit_length()
        if bits <= 64:
            if is_probable_prime(u):
                usable.append(u)
            else:
                got = ecm_factor(u)
                if got:
                    queue.extend((got, u // got))
                else:
                    leftovers.append((u, bits))
            continue
        if time.time() - t0 > time_budget:
            leftovers.append((u, bits))
            continue
        if is_probable_prime(u):
            if bits <= ecpp_limit and str(u) not in certs:
                from Ecpp import gen_chain
                rows = gen_chain(u)
                if rows:
                    certs[str(u)] = rows
                    usable.append(u)
                    log.append(('ecpp-ok', bits))
                else:
                    log.append(('ecpp-fail', bits))
                    leftovers.append((u, bits))
            else:
                log.append(('big-prime-left', bits))
                leftovers.append((u, bits))
            continue
        # composite: ECM budget grows with size
        if bits <= 160:
            got = ecm_factor(u, B1=50000, B2=500000, curves=120)
        elif bits <= 260:
            got = ecm_factor(u, B1=200000, B2=2000000, curves=200)
        else:
            got = ecm_factor(u, B1=50000, B2=500000, curves=40)
        if got:
            queue.extend((got, u // got))
            log.append(('ecm-split', bits))
        else:
            log.append(('composite-left', bits))
            leftovers.append((u, bits))
    return usable, leftovers


def attach_from_cofactor(ff, fixed, z, C, ecpp_limit, certs, added, log, bank_ecpp=None):
    """Attach every usable prime factor of the cofactor C to parent z. Returns #attached."""
    n = 0
    if C in HARD:
        return 0
    # bank-certified large prime cofactors need no ECPP
    if C >= 2 ** 64 and bank_ecpp is not None and str(C) in bank_ecpp and is_probable_prime(C):
        if prime_checker()(C):
            if ff.add_owner(C, z):
                added.append([C, z]); n += 1
                log.append(('bank-prime', C.bit_length()))
            return n
    usable, leftovers = factor_all(C, ecpp_limit, certs, log)
    fresh = [q for q in usable if q not in ff.V and q not in fixed]
    for q in fresh:
        if ff.add_owner(q, z):
            added.append([q, z]); n += 1
    if not fresh and leftovers:
        HARD[C] = True
    return n


def factor_component(n, ecpp_limit, certs, budget, log):
    """Partially factor one sigma component; return certified prime factors found in budget."""
    import time
    import sympy
    t0 = time.time()
    found = []
    fac, rem = trial_factor(n)
    for q in fac:
        if q not in found:
            found.append(q)
    queue = [rem] if rem > 1 else []
    while queue and time.time() - t0 < budget:
        u = queue.pop()
        if u == 1:
            continue
        bits = u.bit_length()
        if bits <= 64:
            if is_probable_prime(u):
                found.append(u)
                continue
        elif is_probable_prime(u):
            if bits <= ecpp_limit:
                from Ecpp import gen_chain
                rows = gen_chain(u)
                if rows:
                    certs[str(u)] = rows
                    found.append(u)
                    log.append(('comp-ecpp-ok', bits))
            continue
        if bits <= 160:
            got = ecm_factor(u, B1=20000, B2=200000, curves=80)
        elif bits <= 500:
            got = ecm_factor(u, B1=50000, B2=500000, curves=120)
        elif bits <= 1400:
            got = ecm_factor(u, B1=200000, B2=2000000, curves=150)
        else:
            got = ecm_factor(u, B1=1000000, B2=10000000, curves=60)
        if got:
            queue.extend((got, u // got))
            log.append(('comp-ecm', bits, got.bit_length()))
        else:
            log.append(('comp-hard', bits))
    return found


def augment_roots(pk, s, fixed, budget, ecpp_limit, certs, log):
    """Factor the sigma components of the exact prefix to promote new true roots of D."""
    extra = []
    comps = []
    for p, e in pk:
        comps.append((p, e, sigma_int(p, e)))
    # smallest components first: cheaper factors, more roots per second
    comps.sort(key=lambda t: t[2].bit_length())
    total = sum(c[2].bit_length() for c in comps)
    for p, e, comp in comps:
        share = max(5.0, budget * comp.bit_length() / total)
        got = factor_component(comp, ecpp_limit, certs, share, log)
        for q in got:
            if q in fixed or q in dict(s.rows) or q in s.bad:
                continue
            if s.D % q == 0 and q not in extra:
                extra.append(q)
    return extra


def grow(tag, pk, bad=(), head=96, steps=40, ecpp_limit=180, verbose=True, save=None,
         augment_budget=0.0, owners0=()):
    s = state(pk, bad)
    fixed = set(s.rows) | set(s.bad)
    roots = discover_roots(s.D, fixed)
    _P, bank_ecpp, _e = build_bank()
    added, certs, log = [], {}, []
    if augment_budget:
        extra = augment_roots(pk, s, fixed, float(augment_budget), ecpp_limit, certs, log)
        if verbose:
            print(f'[{tag}] augmented roots', [(q, q.bit_length()) for q in extra[:10]],
                  'of', len(extra), flush=True)
        roots = sorted(set(roots) | set(extra))
    ff = FF(s, roots, dict(owners0), head, record=True)
    leftovers = {}
    hist = []
    for step in range(steps):
        lb, mark = ff.lower()
        hist.append(digits(lb))
        if verbose:
            print(f'[{tag}] step {step} digits={digits(lb)} owners={len(ff.owners)} certs={len(certs)}', flush=True)
        if lb > B:
            break
        nodes = list(ff.witness(mark))
        n = 0
        step_left = []
        for z, f, C in nodes:
            if C <= 1:
                continue
            seen_before = (z, f, C) in leftovers
            n += attach_from_cofactor(ff, fixed, z, C, ecpp_limit, certs, added, log, bank_ecpp)
            if not seen_before:
                leftovers[(z, f, C)] = True
                if C > 2 ** 64:
                    step_left.append([z, f, C.bit_length(), C])
        if verbose and log[-3:]:
            print(f'   attached={n} log_tail={log[-3:]}', flush=True)
        if n == 0:
            if verbose:
                print(f'   stall; fresh leftovers {[(z, f, b) for z, f, b, _ in step_left][:8]}', flush=True)
            if save:
                json.dump(dict(tag=tag, added=added, ecpp=certs, head=head, bad=list(bad),
                               roots=roots, leftovers=[[z, f, C] for (z, f, C) in leftovers],
                               hist=hist, digits=digits(lb)),
                          open(save, 'w'), separators=(',', ':'))
            break
        if save:
            json.dump(dict(tag=tag, added=added, ecpp=certs, head=head, bad=list(bad),
                           roots=roots, leftovers=[[z, f, C] for z, f, C in leftovers]),
                      open(save, 'w'), separators=(',', ':'))
    lb, mark = ff.lower()
    return lb, ff, added, certs, hist, roots, leftovers


if __name__ == '__main__':
    assert __debug__
    tag = sys.argv[1] if len(sys.argv) > 1 else '12,2,78'
    head = int(sys.argv[2]) if len(sys.argv) > 2 else 96
    lim = int(sys.argv[3]) if len(sys.argv) > 3 else 180
    cells = space()
    pk = cells[tag]
    s = state(pk)
    print(tag, 'base digits', digits(s.base), 'D bits', s.D.bit_length(), flush=True)
    roots = discover_roots(s.D, set(s.rows) | set(s.bad))
    print('roots', [(p, p.bit_length()) for p in roots], flush=True)
    lb, ff, added, certs, hist, roots, leftovers = grow(tag, pk, head=head, steps=30, ecpp_limit=lim)
    print('FINAL digits', digits(lb), 'owners', len(ff.owners), 'new', len(added), 'certs', len(certs), flush=True)
    print('hist', hist, flush=True)
    if lb > B:
        print('WIN', tag, flush=True)
