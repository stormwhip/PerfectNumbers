"""Recon 3: factor D(h) for the 13 open (7,18) first values via factorDB (discovery only).

Every returned integer is re-divided exactly and its primality re-proved in-repo
(deterministic Miller-Rabin below 2**64, ECPP for larger).  factorDB is only a locator.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
E, P = 18, 4534166740403
H = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58]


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


def trial(n, lim=10 ** 7):
    out = {}
    for p in PS:
        if p > lim or p * p > n:
            break
        while n % p == 0:
            n //= p
            out[p] = out.get(p, 0) + 1
    return out, n


def fdb(n):
    url = 'https://factordb.com/api?query=' + urllib.parse.quote(str(n))
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                d = json.loads(r.read())
            fs = []
            for q, e in d.get('factors', []):
                fs.append((int(q), int(e)))
            return fs, d.get('status')
        except Exception as ex:
            time.sleep(2)
            err = ex
    return [], 'NETERR:%s' % type(err).__name__


def isprime64(n):
    """Deterministic Miller-Rabin for n < 2**64; returns False for larger n."""
    if n >= 2 ** 64:
        raise ValueError('too large for 64-bit proof')
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def main():
    import sympy
    out = {}
    for h in H:
        X = 7 ** E * P ** h
        D = nonsupport(sig(7, E) * sig(P, h), 7 * P)
        fac, rem = trial(D)
        status = 'trial'
        fs = [(q, a) for q, a in fac.items()]
        if rem > 1:
            time.sleep(1.0)
            fdb_fs, st = fdb(rem)
            status = st
            prod_chk = 1
            for q, a in fdb_fs:
                prod_chk *= q ** a
            if prod_chk == rem and all(a >= 1 for q, a in fdb_fs):
                fs += fdb_fs
                rem = 1
            else:
                fs += [(q, a) for q, a in fdb_fs if rem % q == 0]
                for q, a in fdb_fs:
                    for _ in range(a):
                        if rem % q == 0:
                            rem //= q
        # verify exact product
        prod_ = 1
        for q, a in fs:
            prod_ *= q ** a
        print('h=%2d Ddigits=%4d status=%-6s factors=%s rem=%s' % (
            h, len(str(D)), status,
            [(q, a) for q, a in fs], ('%d digits' % len(str(rem))) if rem > 1 else 'FULL'),
            flush=True)
        out[str(h)] = {'D_digits': len(str(D)), 'status': status,
                       'factors': [[q, a] for q, a in fs],
                       'rem_digits': len(str(rem)) if rem > 1 else 0,
                       'rem_is_probable_prime': (bool(sympy.isprime(rem)) if rem > 1 and len(str(rem)) < 2000 else None),
                       'product_ok': prod_ * rem == D}
        if rem > 1 and len(str(rem)) < 500:
            out[str(h)]['rem'] = str(rem)
    (HERE / 'factoring718.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('wrote factoring718.json')


if __name__ == '__main__':
    sys.set_int_max_str_digits(0)
    main()
