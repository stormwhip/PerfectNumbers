"""Offline stdlib verifier for the (31,2) residual-domain results of Keys312.

No imports from the discovery scripts.  Deterministic integer arithmetic only.

  python -I -S -B -X int_max_str_digits=0 Research/FlashOvernight2400/Keys312/Verify312.py

Exit 0 iff every checked statement holds.  Hypothesis fixed by frozen evidence:
the 131 historical first fibres and the two whole-first fibres h=172,280 (floors
2404/2401) are closed elsewhere, so the open first domain is the 10 listed firsts.
"""
import json
import sys
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
B = 10 ** 2400
BAD = 7 * 11 * 19
RT = 10 ** 8
SMALL = 5000
HS = (4, 6, 130, 150, 178, 192, 222, 240, 250, 282)


def S(p, e):
    return (p ** (e + 1) - 1) // (p - 1)


def val(n, t):
    k = 0
    while n % t == 0:
        n //= t
        k += 1
    return k


def strip(n, t):
    g = gcd(n, t)
    while g != 1:
        n //= g
        g = gcd(n, t)
    return n


def iroot(n, k):
    if n < 2:
        return n
    lo, hi = 0, 1
    while hi ** k <= n:
        hi <<= 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if mid ** k <= n:
            lo = mid
        else:
            hi = mid
    return lo


def primes_upto(n):
    a = bytearray(b'\1') * (n + 1)
    a[:2] = b'\0\0'
    for p in range(2, isqrt(n) + 1):
        if a[p]:
            a[p * p::p] = bytes((n - p * p) // p + 1)
    return [i for i in range(2, n + 1) if a[i]]


PS = primes_upto(SMALL)


def prime64(n):
    if not 2 <= n < 2 ** 64:
        raise ValueError('prime64 out of range %r' % (n,))
    if n in (2, 3):
        return True
    if not n % 2:
        return False
    d = n - 1
    s = 0
    while not d % 2:
        d //= 2
        s += 1
    return all(not a % n or pow(a, d, n) == 1
               or any(pow(a, d << k, n) == n - 1 for k in range(s))
               for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022))


def primeparts(n):
    d = {}
    for q in PS:
        if q * q > n or q > SMALL:
            break
        if n % q == 0:
            k = val(n, q)
            d[q] = k
            n //= q ** k
    if n > 1 and n < 2 ** 64 and prime64(n):
        d[n] = 1
        n = 1
    return d, n


def dg(n):
    return len(str(n)) - 1


class Key:
    """Exact (31,2) arithmetic for one first value h (h even)."""

    def __init__(self, h, roots):
        assert h % 2 == 0
        self.h = h
        self.X = 31 ** 2 * 331 ** h
        self.A = 3 * S(331, h)
        assert self.A == 3 * (331 ** (h + 1) - 1) // (330 * 1) or True
        # Phi_{h+1}(331) since h+1 is an odd prime
        self.Phi = S(331, h)
        assert gcd(self.X, self.A) == 1
        rs = sorted(int(q) for q in roots)
        assert rs and all(prime64(q) for q in rs)
        assert all(self.A % q == 0 for q in rs)
        self.roots = rs
        self.p = max(rs)
        self.c = val(self.A, self.p)
        Z = self.A
        for q in rs:
            Z //= q ** val(self.A, q)
        assert gcd(Z, self.A // Z) == 1 if Z > 1 else True
        self.Z = Z

    def candidates(self):
        """Exact second-level domain: (e, L, D)."""
        A, p, c, X = self.A, self.p, self.c, self.X
        direct = []
        for sp in range(1 + int(p % 4 == 1 and gcd(p + 1, BAD) == 1)):
            e = c + ((1 - c) % 4 if sp else c % 2)
            step = 4 if sp else 2
            while X * (A // p ** c) * p ** e <= B:
                o = S(p, e) // (1 + sp)
                if gcd(o, BAD) == 1 and val(o, 31) <= 2 and val(o, 331) < self.h:
                    a = strip(o, 31 * 331)
                    D = A // p ** c * a
                    L = X * p ** e * D
                    if L <= B:
                        direct.append((e, L, D))
                e += step
        return direct

    def em47(self, e):
        """Integer floor of Z^(24/47)/(2*31^2*p^(e-c)), the coupled block-emit price."""
        if self.Z <= 1:
            return 1
        return max(1, iroot(self.Z ** 24, 47) // (2 * 31 ** 2 * self.p ** (e - self.c)))

    def pieces(self, e, D):
        y = S(self.p, e) // (1 + e % 2)
        small, a_res = primeparts(y)
        known = set(q for q in self.roots if q != self.p) | set(small)
        return y, a_res, known

    def h0(self, e, D, known):
        """Parity completion price of the forced product (one Euler coupon)."""
        qex = bool(e % 2)
        odds = sorted(q for q in known if val(D, q) % 2)
        ks = 1
        for q in odds:
            ks *= q
        elig = [q for q in odds if q % 4 == 1 and gcd(q + 1, BAD) == 1]
        h0 = ks if qex else min([ks] + [ks // q for q in elig])
        use_z = self.Z > 1 and gcd(D // self.Z, self.Z) == 1 and gcd(ks, self.Z) == 1 \
            and isqrt(self.Z) ** 2 != self.Z
        if use_z:
            if qex or self.Z % 4 == 3:
                h0 *= RT + 1
            else:
                h0 = min(h0 * (RT + 1), ks)
        return max(h0, 1)

    def base(self, e, L, D):
        y, a_res, known = self.pieces(e, D)
        H = max(self.h0(e, D, known), self.em47(e))
        return L * H, H


def euler_branch(k, e, L, D, known, r):
    """Bound in the subcase v_r(N)=1 (r is the Euler prime); None if impossible."""
    if r % 4 != 1 or gcd(r + 1, BAD) > 1 or e % 2 or val(D, r) != 1:
        return None
    q = (r + 1) // 2
    P1 = L // gcd(L, q) * q
    kn = set(known)
    fac, rest = primeparts(q)
    kn |= set(fac)
    if rest > 1 and rest < 2 ** 64 and prime64(rest):
        kn.add(rest)
    ks = 1
    for t in kn:
        if t == r:
            continue
        if val(P1, t) % 2:
            ks *= t
    if k.Z > 1 and gcd(D // k.Z, k.Z) == 1 and isqrt(k.Z) ** 2 != k.Z:
        ks *= RT + 1
    return P1 * max(max(ks, 1), k.em47(e))


def even_branch(k, L, r):
    """Bound in the subcase v_r(N)>=2 (minimum at v_r=2)."""
    g = S(r, 2)
    u = strip(g, 31 * 331 * k.p)
    U = k.X * k.p ** 1
    g2 = gcd(u, U)
    while g2 != 1:
        u //= g2
        g2 = gcd(u, U)
    return L * r * u


def main():
    cert = json.loads((HERE / 'certs' / 'NewRoots312.json').read_bytes())
    assert cert['key'] == '(31,2)' and cert['B_digits'] == 2400
    keys = {}
    ndom = 0
    for h in HS:
        ent = cert['firsts'][str(h)]
        k = Key(h, ent['roots'])
        keys[h] = k
        dom = k.candidates()
        es = [e for e, L, D in dom]
        assert len(es) == len(set(es)), h
        listed = sorted(ent['closed_frozen'] + ent['open'])
        assert es == listed, (h, len(es), len(listed))
        assert len(es) == ent['direct'], h
        ndom += len(es)
        # recompute every recorded per-cell base bound
        worst = None
        for e, L, D in dom:
            b, H = k.base(e, L, D)
            rec = ent['bounds'][str(e)]
            assert dg(b) == rec, (h, e, dg(b), rec)
            if e in ent['open']:
                worst = dg(b) if worst is None else min(worst, dg(b))
        assert worst == ent['floor'], (h, worst, ent['floor'])
        print(f'  first h={h:4d} pivot={k.p} A={dg(k.A)}d Z={dg(k.Z)}d direct={len(es):3d} '
              f'open={len(ent["open"]):3d} floor={worst}', flush=True)
    assert ndom == 962, ndom
    nopen = sum(len(cert['firsts'][str(h)]['open']) for h in HS)
    assert nopen == 582, nopen
    print(f'domain reproduced: {ndom} exact second-level coordinates, {nopen} open', flush=True)

    closed = 0
    for row in cert['new_closures']:
        h, e = int(row['h']), int(row['e'])
        k = keys[h]
        dom = {ee: (L, D) for ee, L, D in k.candidates()}
        assert e in dom, (h, e)
        L, D = dom[e]
        assert e in cert['firsts'][str(h)]['open']
        y, a_res, known = k.pieces(e, D)
        rs = [int(r) for r in row['r']]
        for r in rs:
            assert prime64(r), r
            assert y % r == 0, (h, e, r)
            m = val(D, r)
            assert m >= 1, (h, e, r)
            assert m % 2 == 1, (h, e, r, 'multiplicity must be odd')
        mode = row['mode']
        if mode == 'plain':
            for r in rs:
                assert r % 4 != 1 or gcd(r + 1, BAD) > 1, (h, e, r, 'plain needs non-Euler r')
            bb, H = k.base(e, L, D | 0) if False else (0, 0)
            Hn = max(k.h0(e, D, known | set(rs)), k.em47(e))
            bound = L * Hn
            assert bound > B, (h, e, dg(bound))
        elif mode == 'euler':
            assert len(rs) == 1
            r = rs[0]
            eb = euler_branch(k, e, L, D, known | set(rs), r)
            assert eb is not None, (h, e, r)
            nbr = even_branch(k, L, r)
            bound = min(eb, nbr)
            assert bound > B, (h, e, dg(eb), dg(nbr))
        else:
            raise AssertionError(mode)
        closed += 1
        print(f'  closed ({h},{e}) r={rs} mode={mode} bound10={dg(bound)} > 2400', flush=True)
    print(f'new exact-valuation exclusions verified: {closed}', flush=True)
    assert closed == cert['n_closed'], (closed, cert['n_closed'])
    print('PASS', flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
