"""Independent recon of the 59 remaining (7,12) parents: exact integer base = X * nonsupport(odd sigma(X), X).
Prints only summary statistics; no large integers in output."""
import json, sys
from math import prod, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent / 'DualKeyBreakthrough2400' / 'A' / 'Next712'
B = 10 ** 2400
LOG2B = B.bit_length() - 1


def sig(p, h):
    return (pow(p, h + 1) - 1) // (p - 1)


Q = 16148168401
T = (Q ** 13 - 1) // (Q - 1) // 13
L = 3453283


def isprime(n):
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


assert isprime(Q), 'Q not prime'
assert isprime(T), 'T not prime'
assert isprime(L), 'L=3453283 not prime'
assert Q == sig(7, 12)
assert 13 * T == sig(Q, 12)
assert sig(T, 2) % 3 == 0 and sig(T, 2) % L == 0
assert L != 3 and 173 not in (3, L)

res = json.loads((R / 'Residual.json').read_bytes())
rows = res['remaining']
out = []
for tag in sorted(rows):
    a = tag.split(',')
    f, j = int(a[0]), int(a[1])
    h = int(a[2])
    pk = [(7, 12)]
    if f == 12:
        pk += [(Q, 12), (T, 2)]
    else:
        pk += [(Q, 42), (173, j)]
    if h:
        pk += [(L if f == 12 else 3, h)]
    support = {p for p, _ in pk}
    X = prod(p ** e for p, e in pk)
    S = prod(sig(p, e) for p, e in pk)
    D = S
    for p in support:
        while D % p == 0:
            D //= p
    base = X * D
    out.append((tag, X.bit_length(), S.bit_length(), D.bit_length(), base.bit_length(), LOG2B - base.bit_length(),
                len(str(X)), len(str(base))))
mx = max(r[4] for r in out)
print(f'rows {len(out)}  B bits {B.bit_length()}  LOG2B {LOG2B}')
print('tag  Xbits Sbits Dbits basebits gap(log2B-base)')
for r in out:
    print(f'{r[0]:10s} {r[1]:5d} {r[2]:5d} {r[3]:5d} {r[4]:5d} gap {r[5]:5d}  dec {r[6]},{r[7]}')
print('max base bits', mx, 'min gap', min(r[5] for r in out))
