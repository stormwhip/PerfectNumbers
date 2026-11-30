"""Extract full factorizations of D(h) for the 8 factorable open first values using the
closed Low18 packets (D(h) factors recur: Phi_a(P) | Phi_b(P) when a | b)."""
import gzip
import json
import sys
from math import gcd
from pathlib import Path

R = Path(r'E:\PerfectNumbers\Research')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(R / 'Session20261126'))
sys.path.insert(0, str(R / 'Nov25/Compose'))
from Compose import State  # noqa: E402

E, P = 18, 4534166740403
OPEN = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


def load_packet():
    return json.loads(gzip.decompress((R / 'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))


def sig(z, h):
    return (z ** (h + 1) - 1) // (z - 1)


def nonsupport(x, U):
    g = gcd(x, U)
    while g != 1:
        x //= g
        g = gcd(x, U)
    return x


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b'\0\0'
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = b'\0' * ((n - p * p) // p + 1)
    return [p for p in range(2, n + 1) if s[p]]


PS = primes_upto(10 ** 7)


def main():
    import sympy
    pkt = load_packet()
    cases = pkt['cases']
    allcase_roots = set()
    for row in cases.values():
        allcase_roots.update(row['roots'])
    fdb = json.loads((HERE / 'factoring718.json').read_text(encoding='utf-8'))
    out = {}
    for h in OPEN:
        s = State([(7, E), (P, h)])
        D = s.D
        cand = set(int(q) for q in allcase_roots) | {
            int(q) for q, a in fdb[str(h)]['factors'] if int(q) > 1}
        # trial division factors
        rem = D
        fac = {}
        for q in PS:
            if q * q > rem:
                break
            while rem % q == 0:
                rem //= q
                fac[q] = fac.get(q, 0) + 1
        # closed-case roots that divide D
        for q in sorted(cand):
            if q > 2 and q % 2 and rem % q == 0:
                c = 0
                while rem % q == 0:
                    rem //= q
                    c += 1
                fac[q] = fac.get(q, 0) + c
        # try ecm / sympy on residual if small enough
        if rem > 1 and len(str(rem)) <= 120:
            try:
                fs = sympy.factorint(rem)
                for q, c in fs.items():
                    if sympy.isprime(q):
                        fac[int(q)] = fac.get(int(q), 0) + int(c)
                        rem //= int(q) ** int(c)
            except Exception:
                pass
        prod_ = 1
        for q, c in fac.items():
            prod_ *= q ** c
        complete = prod_ * rem == D
        print('h=%2d D=%d digits  factors=%d  residual=%s  complete=%s' % (
            h, len(str(D)), len(fac), ('%d digits' % len(str(rem))) if rem > 1 else '1',
            complete), flush=True)
        for q, c in sorted(fac.items()):
            print('     %s^%d  digits=%d  prime=%s' % (q, c, len(str(q)), bool(sympy.isprime(q))),
                  flush=True)
        out[str(h)] = {'D_digits': len(str(D)), 'complete': complete,
                       'factors': [[str(q), c] for q, c in sorted(fac.items())],
                       'residual': str(rem) if rem > 1 else None}
    (HERE / 'factorized718.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('wrote factorized718.json')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
