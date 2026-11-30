"""Bounded ECM scan of ALL cyclotomic blocks feeding the (19,46) q^6 57 open cells.

For each block Phi_d(base) (base in {A6, Dp}) the known prime factors (bank roots or
<=10^6) are stripped, then ECM with escalating B1/B2 searches a factor of the residue.
Output is discovery only; every prime used later must be re-proved (prime64 or ECPP rows).
"""
import sys, json, time
from pathlib import Path
from math import isqrt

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


def primes_upto(n):
    c = bytearray([1]) * (n + 1)
    c[0] = c[1] = 0
    for i in range(2, isqrt(n) + 1):
        if c[i]:
            c[i * i::i] = bytearray(len(c[i * i::i]))
    return [i for i in range(3, n + 1) if c[i]]


def main():
    vs, ee, ck = O.extras()
    bank = sorted(set(vs))
    small = primes_upto(10 ** 6)
    targets = []
    for f in (2, 4, 6, 8, 10, 12, 16, 18, 22, 28):
        targets.append(('A6', f, f + 1))
    for g in (2, 4, 6, 8, 10, 12, 16, 18, 20, 26, 28, 30):
        targets.append(('Dp', g, g + 1))
    out = {}
    budget_total = float(sys.argv[1]) if len(sys.argv) > 1 else 1800.0
    t00 = time.time()
    for name, e, n in targets:
        base = A6 if name == 'A6' else Dp
        divisors = [d for d in range(2, n + 1) if n % d == 0]
        for d in divisors:
            if time.time() - t00 > budget_total:
                print('total budget reached', flush=True)
                (REPO / 'Research/FlashOvernight2400/Batch/blockfac_out.json').write_text(
                    json.dumps(out, indent=1))
                return
            x = phi(base, d)
            key = f'Phi{d}({name})'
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
            print(f'--- {key} bits={x.bit_length()} known={sorted(known)} rembits={rem.bit_length()}', flush=True)
            fac = {}
            if rem > 1:
                # quick primality
                if isprime(rem):
                    fac[rem] = 1
                else:
                    for B1, B2, mc in [(2000, 20000, 40), (11000, 110000, 120),
                                       (50000, 500000, 200), (250000, 3000000, 300)]:
                        if time.time() - t00 > budget_total:
                            break
                        t0 = time.time()
                        try:
                            got = ecm(rem, B1=B1, B2=B2, max_curve=mc, seed=7 + B1)
                        except Exception as ex:
                            print('  ecm err', repr(ex)[:80], flush=True)
                            got = []
                        print(f'    B1={B1} got={[str(g)[:18] for g in got]} {round(time.time()-t0,1)}s', flush=True)
                        for g in got:
                            g = int(g)
                            if 1 < g < rem and rem % g == 0 and isprime(g):
                                fac[g] = 1
                        if fac:
                            break
            out[key] = dict(bits=x.bit_length(), known={str(k): v for k, v in known.items()},
                            rem_bits=rem.bit_length(),
                            new_primes=[str(p) for p in fac], rem=str(rem) if rem.bit_length() < 3000 else None)
            (REPO / 'Research/FlashOvernight2400/Batch/blockfac_out.json').write_text(
                json.dumps(out, indent=1))
    print('done', round(time.time() - t00, 1), flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
