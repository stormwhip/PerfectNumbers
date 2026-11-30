"""Core arithmetic for the exact canonical key (31,2) residual domain.

Independent stdlib-only reimplementation of the exact second-level domain of the
12 remaining first fibres (v_331(N)=h) of the frozen (31,2) programme, and of the
per-coordinate lower bounds currently on record for the 582 open coordinates.

Frozen read-only inputs (never modified):
  Research/AstraFinalAfternoon2400/Overnight31Two/ResidualTable.json   (roots of A(h))
  Research/DualKeyBreakthrough2400/Literature/Root31Subrows.json       (cross-check)
  Research/DualKeyBreakthrough2400/Literature/Root31Coupled{47_24,25_13}.json
"""
import json
from fractions import Fraction
from functools import cache
from math import gcd, isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = HERE.parents[1]
LIT = RES / 'DualKeyBreakthrough2400' / 'Literature'
OVER = RES / 'AstraFinalAfternoon2400' / 'Overnight31Two'

B = 10 ** 2400
BAD = 7 * 11 * 19
HS = (4, 6, 130, 150, 172, 178, 192, 222, 240, 250, 280, 282)
RT = 10 ** 8            # rough trial-division threshold of the block emit lemma
SMALL = 5000            # prime-part cutoff of the small-row scan
EMIT_LAMBDA = (13 / 25, 24 / 47)   # the two coupled weights that passed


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


@cache
def primes_upto(n):
    a = bytearray(b'\1') * (n + 1)
    a[:2] = b'\0\0'
    for p in range(2, isqrt(n) + 1):
        if a[p]:
            a[p * p::p] = bytes((n - p * p) // p + 1)
    return [i for i in range(2, n + 1) if a[i]]


PS = primes_upto(SMALL)


@cache
def prime64(n):
    """Deterministic Miller-Rabin for n < 2^64 (the seven-base set)."""
    if n >= 2 ** 64 or n < 2:
        raise ValueError(n)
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


@cache
def roots_of(h):
    d = json.loads((OVER / 'ResidualTable.json').read_bytes())
    if str(h) not in d:
        # h=192: the frozen bank supplies no prime factor of Phi_193(331); root 3 only.
        assert h == 192
        A = 3 * S(331, h)
        assert val(A, 3) >= 1
        return (3,)
    rs = [int(q) for q in d[str(h)]['roots']]
    A = 3 * S(331, h)
    assert all(prime64(q) for q in rs), h
    assert all(A % q == 0 for q in rs), h
    return tuple(rs)


def rough(h):
    """A = 3*Phi_{h+1}(331); Z = exact unfactored cofactor after the certified roots."""
    A = 3 * S(331, h)
    rs = roots_of(h)
    Z = A
    for q in rs:
        Z //= q ** val(A, q)
    assert gcd(Z, A // Z) == 1
    return A, Z, rs


@cache
def candidates(h):
    """Exact second-level domain: (e, L, D) with L = X*p^e*D the forced prefix product."""
    A, Z, rs = rough(h)
    p = max(rs)
    X = 31 ** 2 * 331 ** h
    c = val(A, p)
    direct = []
    for sp in range(1 + int(p % 4 == 1 and gcd(p + 1, BAD) == 1)):
        e = c + ((1 - c) % 4 if sp else c % 2)
        step = 4 if sp else 2
        while X * (A // p ** c) * p ** e <= B:
            o = S(p, e) // (1 + sp)
            if gcd(o, BAD) == 1 and val(o, 31) <= 2 and val(o, 331) < h:
                a = strip(o, 31 * 331)
                D = A // p ** c * a
                L = X * p ** e * D
                if L <= B:
                    direct.append((e, L, D))
            e += step
    return tuple(direct)


@cache
def primeparts(n):
    """Split n into the small certified part (primes<=SMALL, plus a <2^64 prime) and the rest."""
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


def coupled_ok():
    out = {}
    for d, n in ((47, 24), (25, 13)):
        rows = json.loads((LIT / f'Root31Coupled{d}_{n}.json').read_bytes())
        for j, h in enumerate(HS):
            assert rows[j]['h'] == h
            if rows[j]['ok']:
                out.setdefault(h, []).append((n, d))
    return out


COUPLED = coupled_ok()


@cache
def emit_ceils(h):
    """(A47, A2513): floor(Z^(24/47))/(2*31^2) and floor(Z^(13/25))/(2*31^2)."""
    A, Z, rs = rough(h)
    if Z <= 1:
        return 1, 1
    a47 = iroot(Z ** 24, 47) // (2 * 31 ** 2)
    ok2513 = any((n, d) == (13, 25) for (n, d) in COUPLED.get(h, ()))
    a2513 = (iroot(Z ** 13, 25) // (2 * 31 ** 2)) if ok2513 else 0
    return a47, a2513


def cell(h, e, D):
    """Exact pieces of the current third-row bound for one coordinate (h,e).

    Returns dict with the parity/small-row price h0, the block-emit price em and the
    conservative floor bound10 (decimal floor of N), plus the residual output a_res.
    """
    A, Z, rs = rough(h)
    p = max(rs)
    c = val(A, p)
    X = 31 ** 2 * 331 ** h
    y = S(p, e) // (1 + e % 2)
    small, a_res = primeparts(y)
    known = set(q for q in rs if q != p) | set(small)
    qex = bool(e % 2)
    odds = sorted(q for q in known if val(D, q) % 2)
    ks = 1
    for q in odds:
        ks *= q
    elig = [q for q in odds if q % 4 == 1 and gcd(q + 1, BAD) == 1]
    h0 = ks if qex else min([ks] + [ks // q for q in elig])
    zcase = None
    if Z > 1 and gcd(D // Z, Z) == 1 and gcd(ks, Z) == 1 and isqrt(Z) ** 2 != Z:
        if qex or Z % 4 == 3:
            h0 *= RT + 1
            zcase = 'force'
        else:
            h0 = min(h0 * (RT + 1), ks)
            zcase = 'coupon'
    if h0 == 0:
        h0 = 1
    pe = p ** (e - c)
    a47, a2513 = emit_ceils(h)
    em = max(1, isqrt(Z) // (2 * 31 ** 2 * pe))
    emc = max(1, a47 // pe, a2513 // pe)
    H = max(h0, em, emc)
    return {'h': h, 'e': e, 'p': p, 'c': c, 'y': y, 'a_res': a_res,
            'small': small, 'known': sorted(known), 'odds': odds, 'ks': ks,
            'qex': qex, 'h0': h0, 'em': em, 'emc': emc, 'zcase': zcase,
            'H': H, 'bound10': len(str(L * H)) - 1 if (L := (31 ** 2 * 331 ** h) * p ** e * D) else 0}


def frozen_remaining():
    d = json.loads((LIT / 'Root31Frozen.json').read_bytes())
    out = {}
    for h in HS:
        if str(h) not in d:      # 172/280 already closed by whole-first forests
            out[h] = None
            continue
        row = d[str(h)]
        out[h] = {'direct': row['direct'],
                  'closed': sorted(row['closed_second']),
                  'remaining': sorted(row['remaining_second']),
                  'floor': row['floor']}
    return out


def main():
    rem = frozen_remaining()
    tot = 0
    bad = 0
    for h in HS:
        cand = candidates(h)
        dom = [e for e, L, D in cand]
        if rem[h] is None:
            A, Z, rs = rough(h)
            print(f'h={h} CLOSED-BY-ROW  Z={len(str(Z))}d roots={len(rs)} direct={len(dom)}',
                  flush=True)
            continue
        assert len(dom) == rem[h]['direct'], (h, len(dom), rem[h]['direct'])
        assert set(dom) == set(rem[h]['closed']) | set(rem[h]['remaining']), h
        A, Z, rs = rough(h)
        print(f'h={h} p={max(rs)} A={len(str(A))}d Z={len(str(Z))}d roots={len(rs)} '
              f'direct={len(dom)} rem={len(rem[h]["remaining"])} Z4mod={Z % 4 if Z > 1 else "-"}',
              flush=True)
        rowmin = None
        for e, L, D in cand:
            if e not in rem[h]['remaining']:
                continue
            cc = cell(h, e, D)
            tot += 1
            if rowmin is None or cc['bound10'] < rowmin:
                rowmin = cc['bound10']
        print(f'   recomputed worst remaining bound10 = {rowmin} (recorded floor {rem[h]["floor"]})',
              flush=True)
        if rowmin != rem[h]['floor']:
            bad += 1
            print(f'   MISMATCH {h}', flush=True)
    print('cells', tot, 'mismatched h', bad, flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
