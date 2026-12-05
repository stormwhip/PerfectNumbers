"""Cold reconnaissance of compulsory prime-index cyclotomic residuals for canonical (7,24)."""
import argparse
import json
from math import gcd, isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Round2'))
from Batch7ScalingReplay import C, Q, domain

FIRST = (18, 30, 36, 46)
CAP = 100_000


def primes(cap):
    sieve = bytearray(b'\1') * (cap + 1)
    for p in range(2, isqrt(cap) + 1):
        if sieve[p]:
            sieve[p*p:cap+1:p] = b'\0' * ((cap - p*p)//p + 1)
    return [p for p in range(2, cap + 1) if sieve[p]]


def strip(n, p):
    height = 0
    while n % p == 0:
        n //= p
        height += 1
    return n, height


def census():
    # This book is an untrusted nomination source. Each accepted hit is checked.
    book = json.loads((HERE.parent / 'Round3' / 'SevenSharedFactors.json').read_bytes())
    output = {}
    xs = primes(CAP)
    for f in FIRST:
        d = f + 1
        assert d in xs and f in domain()[0]
        x = C.State([(7, 24), (Q, f)])
        assert not x.conflict
        n = C.sigma(Q, f)
        factors = {}
        names = {d} | {p for p in xs if p % (2*d) == 1}
        names.update(map(int, book.get(f'{Q},{f}', ())))
        for p in sorted(names):
            if p > 1 and n % p == 0:
                assert p == d or p % (2*d) == 1
                n, h = strip(n, p)
                certified = p < 2**64 and C.pc.prime64(p)
                factors[str(p)] = {'height': h, 'prime64': certified,
                                   'divides_unpaid_output': x.D % p == 0}
        assert n > 1
        output[f] = {'index': d, 'factors': factors, 'residual_bits': n.bit_length(), 'residual': str(n)}
    for f, row in output.items():
        for g in FIRST:
            if g > f:
                assert gcd(int(row['residual']), int(output[g]['residual'])) == 1
    return {'key': [7,24], 'trial_limit': CAP, 'firsts': output, 'coverage_delta': 0}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--first', type=int, choices=FIRST, help='print only one exact residual')
    args = parser.parse_args()
    result = census()
    print(json.dumps(result, indent=2) if args.first is None else result['firsts'][args.first]['residual'])
