"""Keywise certified rough-block square-completion scan over the 43-key ledger.

Extends the frozen 44-key scan (Research/DualKeyBreakthrough2400/Theory/Scan.py) in three
sound ways; see Theory.md for the statement and proof of the underlying lemma:

  (K1) keywise certified roughness: after stripping all primes <= 10^5, every prime divisor
       q of a cyclotomic block Phi_d(p) satisfies q = 1 (mod 2d) once q > d.  We sieve the
       full arithmetic progression q = 1 (mod 2d) up to R = 10^8 and divide out every such
       prime, so the residual is certified R-rough (deterministic trial division only).
  (K2) exact square-free residuals: an R-rough nonsquare residual x with x < R^3 is prime
       or a product of two distinct primes, hence x itself is the square-free kernel of that
       block; it is used exactly instead of its one-prime bound.
  (K3) raised Euler-refund search cap: the minimum reflux quotient m is searched up to
       M = 10^7 instead of 5*10^3 (exhaustive in the proven search window).

No probable-prime test is used.  Only exact integer arithmetic.

Usage: python -I -S -B -X int_max_str_digits=0 Scan2.py [--record]
"""
import json
import sys
from collections import Counter
from functools import cache
from math import gcd, isqrt, lcm, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'OpenFrontier.json'
FROZEN = HERE.parents[1] / 'DualKeyBreakthrough2400' / 'Theory' / 'Scan.json'
B = 10 ** 2400
R = 10 ** 8          # certified roughness
M = 10 ** 7          # Euler refund search cap
SMALL = 10 ** 5      # frozen small-prime strip bound
R3 = R ** 3

# one global sieve: primes <= R, and the small-prime strip list
SV = bytearray(b'\x01') * (R + 1)
SV[0:2] = bytes(2)
for i in range(2, isqrt(R) + 1):
    if SV[i]:
        SV[i * i::i] = bytes((R - i * i) // i + 1)
PSMALL = [i for i in range(2, SMALL + 1) if SV[i]]


@cache
def phi(p, d):
    x = p ** d - 1
    for k in range(1, d):
        if d % k == 0:
            x //= phi(p, k)
    return x


def first(a, mod, lo):
    return lo + (a - lo) % mod


def ret2(b, d, p, e, cap):
    """Minimum reflux quotient m over candidates q = 2*p^s*m - 1 dividing b, m odd,
    q > 10^5, searched exhaustively for m < cap; returns (best, found).
    best == cap means: no candidate with m < cap exists (all necessary conditions used)."""
    best = cap
    t = 1
    for s in range(e + 1):
        if 2 * t - 1 > b:
            break
        if gcd(t, d) == 1:
            u = first(pow(t, -1, d), d, 1)
            u += d * (u % 2 == 0)
            lo = max(1, (SMALL + 2 + 2 * t - 1) // (2 * t))
            hi = min(best - 1, (b + 1) // (2 * t))
            a = first(u, 2 * d, lo)
            if a <= hi:
                q0 = 2 * t * a - 1
                q1 = 2 * t * hi - 1
                k0 = first(-b, 2 * t, (b + q1 - 1) // q1)
                k1 = b // q0
                if len(range(a, hi + 1, 2 * d)) <= (k1 - k0) // (2 * t) + 1:
                    for m in range(a, hi + 1, 2 * d):
                        if b % (2 * t * m - 1) == 0:
                            best = m
                            break
                else:
                    for k in range(k0, k1 + 1, 2 * t):
                        if b % k:
                            continue
                        q = b // k
                        m = (q + 1) // (2 * t)
                        if 2 * t * m == q + 1 and a <= m <= hi and m % (2 * d) == u % (2 * d) and m < best:
                            best = m
        t *= p
    return best


def run(p, e):
    A = (p ** (e + 1) - 1) // (p - 1)
    mult = Counter()          # total exponent of every known prime in A
    blocks = []               # (d, residual, contribution c, exact?, residual mod 4, a3)
    trials = 0
    for d in range(2, e + 2):
        if (e + 1) % d:
            continue
        x = phi(p, d)
        for r in PSMALL:
            if x % r == 0:
                c = 0
                while x % r == 0:
                    x //= r
                    c += 1
                mult[r] += c
            if x == 1:
                break
        if x == 1:
            continue
        sq = isqrt(x)
        if sq * sq == x:
            continue                       # residual square: no odd-multiplicity prime left here
        step = 2 * d
        q = first(1, step, SMALL + 1)
        while q <= R:
            if SV[q] and x % q == 0:
                c = 0
                while x % q == 0:
                    x //= q
                    c += 1
                mult[q] += c
                trials += 1
                if x == 1:
                    break
            q += step
        if x == 1:
            continue
        sq = isqrt(x)
        if sq * sq == x:
            continue
        exact = x < R3
        a = first(1, step, R + 1)
        a3 = a if a % 4 == 3 else a + step
        host3 = x % 4 == 3
        c = x if exact else (a3 if host3 else a)
        blocks.append((d, x, c, exact, x % 4, a3))
    named = sorted(r for r, v in mult.items() if v % 2)
    namedprod = prod(named)
    base = namedprod * prod(b[2] for b in blocks)
    opts = [base]
    for r in named:
        if r % 4 == 1:
            m = (r + 1) // 2
            while m % p == 0:
                m //= p
            opts.append(max(base // r, lcm(namedprod // r, m)))
    for d, x, c, exact, xmod4, a3 in blocks:
        if exact and xmod4 == 1:
            m = ret2(x, d, p, e, M)
            opts.append(max(base // x, m))
        elif exact and xmod4 == 3:
            m = ret2(x, d, p, e, M)
            opts.append(max((base // x) * a3, m))
        elif xmod4 == 1:
            m = ret2(x, d, p, e, M)
            opts.append(max(base // c, m))
        # x = 3 (mod 4), not exact: the guaranteed 3 (mod 4) prime keeps H >= base
    h = min(opts)
    lower = p ** e * A * h
    return dict(p=p, e=e, R=R, M=M, trials=trials,
                blocks=[[d, len(str(x)), int(exact), x % 4, len(str(c))] for d, x, c, exact, xm, a3 in blocks],
                named=[r for r in named],
                base_digits=len(str(base)), h_digits=len(str(h)),
                floor=len(str(lower)) - 1, lower=str(lower),
                closed=lower > B)


def main():
    assert __debug__
    data = json.loads(LEDGER.read_bytes())
    keys = sorted(tuple(map(int, k.split(','))) for k in data['KeyToShards'])
    assert len(keys) == 43
    frozen = {(r['p'], r['e']): r for r in json.loads(FROZEN.read_bytes())['rows']}
    rows = []
    for p, e in keys:
        row = run(p, e)
        fz = frozen.get((p, e))
        row['frozen_floor'] = fz['new_floor'] if fz else None
        row['gain'] = None if fz is None else row['floor'] - fz['new_floor']
        rows.append(row)
        print(p, e, 'floor', row['floor'], 'frozen', row['frozen_floor'], 'gain', row['gain'],
              'h_digits', row['h_digits'], 'base_digits', row['base_digits'],
              'blocks', len(row['blocks']), 'named', len(row['named']), flush=True)
    obj = dict(R=R, M=M, small=SMALL, keys=len(rows), rows=rows)
    print('keys', len(rows), 'gains', sum(1 for r in rows if (r['gain'] or 0) > 0),
          'max_gain', max((r['gain'] or 0) for r in rows), 'closures', sum(r['closed'] for r in rows))
    out = HERE / 'certs' / 'Scan2.json'
    out.parent.mkdir(exist_ok=True)
    if '--record' in sys.argv:
        out.write_text(json.dumps(obj, indent=1) + '\n', encoding='utf8')
        print('recorded', out)
    elif out.exists():
        old = json.loads(out.read_bytes())
        assert old == obj, 'replay does not match recorded certificate'
        print('replay matches recorded certificate')


if __name__ == '__main__':
    main()
