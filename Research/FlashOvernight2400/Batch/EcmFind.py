"""(19,46) q^6: ECM discovery of new prime divisors of D for the closest open cells.

Discovery side only.  Any factor found still needs (a) exact divisibility and valuation in
D, (b) deterministic primality (prime64 or an ECPP chain replayed by PrimeCheck.level),
before it can be used as a forest root.
"""
import sys, json, time
from pathlib import Path
from math import gcd, isqrt

REPO = Path(r"E:\PerfectNumbers")
sys.path.insert(0, str(REPO / 'Research/Conserved2400/C/Phase2'))
sys.set_int_max_str_digits(0)
import Other46 as O

C, B = O.C, O.B
q, g0, g1, Dp = O.q, O.g0, O.g1, O.D
CELLS = [(16, 16), (10, 2), (4, 18), (16, 6), (2, 14), (2, 26)]
LIM = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6


def primes_upto(n):
    c = bytearray([1]) * (n + 1)
    c[0] = c[1] = 0
    for i in range(2, isqrt(n) + 1):
        if c[i]:
            c[i * i::i] = bytearray(len(c[i * i::i]))
    return [i for i in range(2, n + 1) if c[i]]


def strip(n, primes):
    fs = {}
    for p in primes:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            fs[p] = e
            if n == 1:
                break
        if p * p > n:
            if n > 1:
                fs[n] = fs.get(n, 0) + 1
                n = 1
            break
    return fs, n


def main():
    import sympy
    from sympy.ntheory.ecm import ecm
    t00 = time.time()
    primes = primes_upto(LIM)
    print('trial primes', len(primes), flush=True)
    vs, ee, ck = O.extras()
    vset = sorted(set(vs))
    print('bank vertices', len(vset), flush=True)
    results = {}
    for f, g in CELLS:
        st = C.State([(19, 46), (q, 6), (g0, f), (Dp, g)])
        fs, rem = strip(st.D, primes)
        # divide out every known bank vertex (already usable as a root)
        banked = []
        for v in vset:
            if rem % v == 0:
                e = 0
                while rem % v == 0:
                    rem //= v
                    e += 1
                banked.append((v, e))
        print(f'=== cell {f},{g} Dag={len(str(st.D))} strip={sorted(fs)} '
              f'banked_big={[(str(v)[:14], e) for v, e in banked if e]} rembits={rem.bit_length()}', flush=True)
        found = []
        cur = rem
        # split perfect powers / prime first
        if cur > 1 and sympy.isprime(cur):
            found.append(cur)
            cur = 1
        rounds = [(10000, 100000, 120), (50000, 500000, 240), (250000, 3000000, 600)]
        for B1, B2, mc in rounds:
            if cur == 1 or time.time() - t00 > 900:
                break
            t0 = time.time()
            try:
                fac = ecm(cur, B1=B1, B2=B2, max_curve=mc, seed=1024 + B1)
            except Exception as e:
                print('  ecm err', repr(e)[:100], flush=True)
                fac = []
            print(f'  B1={B1} curves={mc} got={[str(x)[:20] for x in fac]} t={round(time.time()-t0,1)}s', flush=True)
            for x in fac:
                x = int(x)
                if 1 < x < cur and cur % x == 0 and x not in found:
                    found.append(x)
            if found:
                break
        results[f'{f},{g}'] = [int(x) for x in found]
        print(f'  cell {f},{g} factors: {[(x.bit_length(), str(x)[:24]) for x in found]}', flush=True)
    (REPO / 'Research/FlashOvernight2400/Batch/ecm46_out.json').write_text(json.dumps(results, indent=1))
    print('done', round(time.time() - t00, 1), 's', flush=True)


if __name__ == '__main__':
    assert __debug__
    main()
