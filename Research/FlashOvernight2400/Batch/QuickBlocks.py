"""Targeted bounded factorisation of the (19,46) q^6 blocks that still block the 45 open cells.

Strips all bank vertices and all primes <= 10^6, then bounded Pollard-Brent / ECM rounds.
Only prime factors (isprime) are reported; every factor still needs its own prime proof
(<2^64 deterministic MR or an EcppGen chain) before it can be used as a forest root.
Discovery side (needs sympy): plain python.
"""
import sys, json, time
from pathlib import Path
from math import gcd

sys.set_int_max_str_digits(0)
import sympy
from sympy import isprime
from sympy.ntheory.ecm import ecm

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
import Other46 as O

A6, Dp = O.g0, O.D


def phi(base, d):
    return int(sympy.cyclotomic_poly(d, sympy.Symbol('x')).subs(sympy.Symbol('x'), base))


def rho(n, iters=400000, seed=1):
    y, c, m, g, r = (seed * 1234567 + 2) % n, 1, 128, 1, 1
    x = ys = y
    cnt = 0
    while g == 1 and cnt < iters:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
            g = gcd(x - y, n)
            k += m
        r <<= 1
        cnt += r
    if g == n:
        g = 1
        while g == 1 and cnt < iters * 3:
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
            cnt += 1
    return g if 1 < g < n else None


# blocks needed by the still-open cells; smaller ones first
TARGETS = [
    ('Phi5(D)', Dp, 5), ('Phi11(D)', Dp, 11), ('Phi13(D)', Dp, 13),
    ('Phi17(D)', Dp, 17), ('Phi19(D)', Dp, 19),
    ('Phi13(A6)', A6, 13), ('Phi17(A6)', A6, 17), ('Phi19(A6)', A6, 19),
]


def main():
    vs, ee, ck = O.extras()
    bank = sorted(set(vs))
    small = [2, 3]
    c = bytearray([1]) * (10 ** 6 + 1)
    c[0] = c[1] = 0
    for i in range(2, 1001):
        if c[i]:
            c[i * i::i] = bytearray(len(c[i * i::i]))
    small = [i for i in range(3, 10 ** 6 + 1) if c[i]]
    t00 = time.time()
    budget = float(sys.argv[1]) if len(sys.argv) > 1 else 900
    out = {}
    for name, base, d in TARGETS:
        if time.time() - t00 > budget:
            break
        x = phi(base, d)
        rem = x
        known = {}
        for p in small:
            if rem % p == 0:
                v = 0
                while rem % p == 0:
                    rem //= p
                    v += 1
                known[p] = known.get(p, 0) + v
        for p in bank:
            if rem % p == 0:
                v = 0
                while rem % p == 0:
                    rem //= p
                    v += 1
                known[p] = known.get(p, 0) + v
        print(f'--- {name} bits={x.bit_length()} rembits={rem.bit_length()}', flush=True)
        found = []
        if rem > 1:
            if isprime(rem):
                found = [rem]
            else:
                for seed in range(1, 4):
                    f = rho(rem, iters=200000, seed=seed)
                    if f:
                        break
                if f is None:
                    for B1, B2, mc in [(2000, 20000, 60), (11000, 110000, 150),
                                       (50000, 500000, 250)]:
                        if time.time() - t00 > budget:
                            break
                        t0 = time.time()
                        try:
                            got = ecm(rem, B1=B1, B2=B2, max_curve=mc, seed=13 + B1)
                        except Exception:
                            got = []
                        print(f'    {name} B1={B1} got={[str(g)[:20] for g in got]} '
                              f'{round(time.time()-t0,1)}s', flush=True)
                        for g in got:
                            g = int(g)
                            if 1 < g < rem and rem % g == 0:
                                f = g
                                break
                        if f:
                            break
                if f:
                    work = [f, rem // f]
                    while work:
                        m = work.pop()
                        if m == 1:
                            continue
                        if isprime(m):
                            found.append(m)
                        else:
                            g2 = rho(m, iters=200000, seed=7)
                            if g2:
                                work.extend([g2, m // g2])
            found = [p for p in found if isprime(p)]
        print(f'  {name}: new prime factors {[(p.bit_length(), str(p)[:22]) for p in found]}', flush=True)
        out[name] = dict(bits=x.bit_length(), rem_bits=rem.bit_length(),
                         known={str(k): v for k, v in known.items()},
                         new_primes=[str(p) for p in found],
                         rem=str(rem) if rem.bit_length() < 4096 else None)
        (REPO / 'Research/FlashOvernight2400/Batch/quickblocks_out.json').write_text(
            json.dumps(out, indent=1))
    print('done', round(time.time() - t00, 1), 's')


if __name__ == '__main__':
    assert __debug__
    main()
