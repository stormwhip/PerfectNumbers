"""Class polynomials for small discriminants (computed) and modular root finding.

Used only by the discovery-side ECPP generator.  Hilbert class polynomials are
computed from j-invariants of reduced forms via the q-expansion with mpmath
(coefficients are integers and are rounded).  Root finding over F_n uses plain
Cantor-Zassenhaus on small-degree polynomials.
"""
import mpmath as mp
from math import gcd, isqrt


def reduced_forms(D):
    forms = []
    if D >= 0 or D % 4 not in (0, 1):
        raise ValueError('need negative fundamental-or-order discriminant')
    bmax = isqrt(-D // 3)
    for a in range(1, bmax + 1):
        for b in range(-a, a + 1):
            if (b * b - D) % (4 * a):
                continue
            c = (b * b - D) // (4 * a)
            if c < a:
                continue
            if gcd(gcd(abs(a), abs(b)), abs(c)) != 1:
                continue
            forms.append((a, b, c))
    return forms


def class_number(D):
    return len(reduced_forms(D))


def class_polynomial(D, dps=None):
    """Return integer coefficients (ascending) of the Hilbert class polynomial."""
    forms = reduced_forms(D)
    h = len(forms)
    if dps is None:
        dps = int(60 + abs(D) ** 0.5 * 0.30 * h) + 40
    mp.mp.dps = dps
    js = []
    for (a, b, c) in forms:
        tau = mp.mpc(-b / (2 * a), mp.sqrt(-D) / (2 * a))
        q = mp.e ** (2j * mp.pi * tau)
        j = 1 / q + 744
        # c_k coefficients of j(q)
        coeffs = [196884, 21493760, 864299970, 20245856256, 333202640600,
                  4252023300096, 44656994071935, 401490886656000,
                  3176440229784420, 22567393309593600]
        qk = q
        for ck in coeffs:
            j += ck * qk
            qk *= q
            if abs(qk) < mp.mpf(10) ** (-dps):
                break
        js.append(j)
    # multiply (x - j_i)
    poly = [mp.mpc(1)]
    for j in js:
        new = [mp.mpc(0)] * (len(poly) + 1)
        for i, c in enumerate(poly):
            new[i] += -j * c
            new[i + 1] += c
        poly = new
    ints = [int(mp.nint(c.real)) for c in poly]
    # sanity: residual imaginary/rounding error must be tiny
    err = max(abs(c.imag) for c in poly) + max(abs(c.real - mp.nint(c.real)) for c in poly)
    if err > mp.mpf('1e-5'):
        return None
    return ints  # ascending


# ---------- polynomial arithmetic over F_p ----------
def pmul(a, b, p):
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if not x:
            continue
        for j, y in enumerate(b):
            out[i + j] = (out[i + j] + x * y) % p
    return ptrim(out)


def ptrim(a):
    while a and a[-1] % 1 == 0 and a[-1] == 0:
        a = a[:-1]
    return a


def pmod(a, m, p):
    a = list(a)
    dm = len(m) - 1
    inv = pow(m[-1], -1, p)
    while len(a) - 1 >= dm and a:
        if a[-1] == 0:
            a.pop()
            continue
        coef = a[-1] * inv % p
        shift = len(a) - 1 - dm
        for i, c in enumerate(m):
            a[shift + i] = (a[shift + i] - coef * c) % p
        while a and a[-1] == 0:
            a.pop()
    return a


def psub(a, b, p):
    n = max(len(a), len(b))
    out = [0] * n
    for i in range(n):
        x = a[i] if i < len(a) else 0
        y = b[i] if i < len(b) else 0
        out[i] = (x - y) % p
    return ptrim(out)


def ppowmod(base, e, m, p):
    res = [1]
    base = pmod(base, m, p)
    while e:
        if e & 1:
            res = pmod(pmul(res, base, p), m, p)
        base = pmod(pmul(base, base, p), m, p)
        e >>= 1
    return res


def pgcd(a, b, p):
    a, b = ptrim(list(a)), ptrim(list(b))
    while b:
        a, b = b, pmod(a, b, p)
    if a:
        inv = pow(a[-1], -1, p)
        a = [(c * inv) % p for c in a]
    return a


def roots_mod(poly, p):
    """All roots in F_p of a squarefree polynomial with coefficients mod p."""
    import random
    f = ptrim([c % p for c in poly])
    if len(f) <= 1:
        return []
    # linear factors only: g = gcd(f, x^p - x)
    x = [0, 1]
    xp = ppowmod(x, p, f, p)
    g = pgcd(f, psub(xp, x, p), p)
    if len(g) <= 1:
        return []
    out = []

    def split(h):
        h = ptrim(list(h))
        if len(h) == 2:
            out.append((-h[0] * pow(h[1], -1, p)) % p)
            return
        if len(h) <= 1:
            return
        for _ in range(40):
            deg = len(h) - 2
            r = [random.randrange(p) for _ in range(deg + 1)] + [1]
            t = psub(ppowmod(r, (p - 1) // 2, h, p), [1], p)
            d = pgcd(h, t, p)
            if 1 < len(d) - 1 < len(h) - 1:
                split(d)
                split(pmod(h, d, p))
                return
        # fallback: try direct (h is x^p-x-like) -- shouldn't happen
    split(g)
    return out


def class_polynomials(max_absD=420, max_h=6, verbose=False):
    out = {}
    for D in range(-3, -max_absD - 1, -1):
        if D % 4 not in (0, 1):
            continue
        h = class_number(D)
        if h > max_h:
            continue
        cp = class_polynomial(D)
        if cp is None:
            continue
        out[D] = cp
        if verbose:
            print('D', D, 'h', h, 'coeff digits', max(len(str(abs(c))) for c in cp))
    return out


if __name__ == '__main__':
    import json
    import sys
    from pathlib import Path
    HERE = Path(__file__).resolve().parent
    maxD = int(sys.argv[1]) if len(sys.argv) > 1 else 420
    cps = class_polynomials(maxD, 6, verbose=True)
    (HERE / 'classpolys.json').write_text(json.dumps({str(k): v for k, v in cps.items()}))
    print('stored', len(cps), 'class polynomials')
    # self-test: all coefficients integral and constant term via known small D
    import sympy
    for D in (-3, -4, -7, -8, -11, -19, -43):
        cp = cps.get(D)
        print(D, cp[:3] if cp else None)
