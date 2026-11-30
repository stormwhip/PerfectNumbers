"""Lead recon: (7,18) remaining live first values. Exact base = X * nonsupport(odd sigma(X), X).
Structural statistics only. Independent of packet code (reimplements sigma/nonsupport)."""
import gzip, json
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 4534166740403
E = 18
B = 10 ** 2400
LIVE = [2, 4, 6, 8, 12, 22, 28, 30, 36, 40, 42, 46, 58, 66]


def sig(p, h):
    return (pow(p, h + 1) - 1) // (p - 1)


def mr64(n):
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
        x = pow(a % n, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


assert mr64(P), 'pivot P not prime'
S7 = sig(7, E)
assert S7 % P == 0, 'P does not divide sigma(7^18)'
C7 = S7 // P
assert mr64(C7) or C7 > 1, 'cofactor of sigma(7^18)'
print('sigma(7^18)=P*', C7, 'C7 prime?', mr64(C7) if C7 < 2**64 else 'big', 'bits', C7.bit_length())

# certified primes from the Low18 packet bank, plus small primes; used only as candidate roots for statistics.
raw = json.loads(gzip.decompress((ROOT / 'Research/FinalNight2400/LowSeven/Low18.json.gz').read_bytes()))
bank = {int(k) for k in raw['ecpp']}
print('Low18 ecpp bank size', len(bank))

rows = []
for h in LIVE:
    X = 7 ** E * P ** h
    S = S7 * sig(P, h)
    D = S
    for q in (7, P):
        while D % q == 0:
            D //= q
    base = X * D
    # certified-bank roots dividing D
    roots = sorted(q for q in bank if D % q == 0)
    # also strip any bank primes from D conceptually? keep stats
    rows.append((h, X.bit_length(), S.bit_length(), D.bit_length(), base.bit_length(), B.bit_length() - base.bit_length(),
                 len(str(base)) - 1, len(roots)))
rows.sort()
print(f'{"h":>3} {"Xbits":>6} {"Sbits":>6} {"Dbits":>6} {"basebits":>8} {"gap":>6} {"dec_digits":>10} {"bank_roots":>10}')
for r in rows:
    print(f'{r[0]:>3} {r[1]:>6} {r[2]:>6} {r[3]:>6} {r[4]:>8} {r[5]:>6} {r[6]:>10} {r[7]:>10}')
