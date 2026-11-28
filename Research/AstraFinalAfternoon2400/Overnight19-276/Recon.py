"""Recon for (19,276): exact state, D factorization, bank coverage.

Frozen: N odd perfect <=10^2400, canonical root 19, v_19(N)=276, first pivot
t = 1176672733 = the forced odd prime of sigma(19^276) (bank key '19 277');
residual first exponents f in {2,8,16,28} (f=1,18 already excluded by the
registered ledger).  For even f the Euler prime is external.

Run inside WSL (bank access):
    python3 Recon.py
Outputs recon.json.
"""
from math import gcd, isqrt
from pathlib import Path
import json
import sys

sys.set_int_max_str_digits(0)
R = Path('/mnt/e/PerfectNumbers')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Research/AstraFinalAfternoon2400/OvernightEvidenceAudit/bank'))
import bank_query as BQ                                    # noqa: E402

B = 10 ** 2400
T = 1176672733
BANK = BQ.Bank()
SMALL = [p for p in range(2, 100000) if all(p % q for q in range(2, isqrt(p) + 1))]


def is_prime64(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        v = pow(a, d, n)
        if v in (1, n - 1):
            continue
        for _ in range(s - 1):
            v = v * v % n
            if v == n - 1:
                break
        else:
            return False
    return True


def rho(n, rounds=400000):
    if n % 2 == 0:
        return 2
    c = 1
    while rounds > 0 and c < 40:
        x = y = 2
        d = 1
        while d == 1 and rounds > 0:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
            rounds -= 1
        if 1 < d < n:
            return d
        c += 1
    return None


def trial(n, limit=100000):
    out = {}
    for p in SMALL:
        if p > limit:
            break
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out[p] = e
        if p * p > n:
            break
    return n, out


def factor_partial(n, depth=0):
    """Best-effort factorization into (proven-prime64 | composite) parts."""
    n, out = trial(n)
    if n == 1:
        return out, {}
    if is_prime64(n) or (n.bit_length() < 64 and n > 1):
        return out, ({n: 1} if n > 1 else {})
    if n.bit_length() > 400 or depth > 10:
        return out, {n: 1}
    d = rho(n)
    if d is None:
        return out, {n: 1}
    o1, c1 = factor_partial(d, depth + 1)
    o2, c2 = factor_partial(n // d, depth + 1)
    merged = dict(out)
    for src in (o1, o2):
        for p, e in src.items():
            merged[p] = merged.get(p, 0) + e
    comp = {}
    for src in (c1, c2):
        for q, e in src.items():
            comp[q] = comp.get(q, 0) + e
    return merged, comp


def sig_odd(p, a):
    s = (p ** (a + 1) - 1) // (p - 1)
    return s // 2 if a % 2 else s


def main():
    S19 = sig_odd(19, 276)
    assert S19 == (19 ** 277 - 1) // 18
    assert S19 % T == 0
    vT19 = 0
    x = S19
    while x % T == 0:
        x //= T
        vT19 += 1
    out = dict(t=T, S19_digits=len(str(S19)), v_t_S19=vT19,
               S19_left_after_t=list(factor_partial(x)))
    # bank views
    bank_rows = {}
    for key in ('19 2', '19 277', f'{T} 3', f'{T} 9', f'{T} 17', f'{T} 29'):
        fs = BANK.lookup(key)
        bank_rows[key] = [str(v) for v in fs]
    out['bank'] = bank_rows
    # residual fibers
    fib = {}
    for f in (2, 8, 16, 28):
        phi = (T ** (f + 1) - 1) // (T - 1)          # f+1 prime for 2,16,28; 9 for f=8
        assert (f + 1) in (3, 9, 17, 29)
        X = 19 ** 276 * T ** f
        Y = S19 * phi
        D = Y // gcd(Y, X)
        known, unknown = factor_partial(D)
        # known-only product digits
        prod_known = 1
        for p, e in known.items():
            prod_known *= p ** e
        fib[f] = dict(
            f=f, phi_digits=len(str(phi)), X_digits=len(str(X)),
            Y_digits=len(str(Y)), D_digits=len(str(D)),
            known=[str(p) for p in sorted(known)],
            known_exponents={str(p): e for p, e in sorted(known.items())},
            known_digits=len(str(prod_known)),
            unknown=[str(q) for q in sorted(unknown)],
            unknown_digits=sum(len(str(q)) for q in unknown),
            remaining_digits=len(str(D // prod_known)) if D != prod_known else 0,
            base_digits=len(str(X * D)),
        )
        print(f'f={f}: D {fib[f]["D_digits"]}d, known primes '
              f'{len(known)}, known {fib[f]["known_digits"]}d, unknown '
              f'{len(unknown)} parts tot {fib[f]["unknown_digits"]}d, '
              f'X*D {fib[f]["base_digits"]}d', flush=True)
    out['fibers'] = fib
    (HERE / 'recon.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('WROTE recon.json')


if __name__ == '__main__':
    main()
