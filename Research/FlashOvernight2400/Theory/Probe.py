"""Probe the 43-key ledger structure: block count, residual sizes, frozen floors.

Read-only exploration; prints one compact line per key.
"""
import json
from pathlib import Path
from math import gcd, isqrt, prod

H = Path(__file__).resolve().parent
FR = H.parents[1] / 'DualKeyBreakthrough2400' / 'OpenFrontier.json'

# deterministic prime list below 10^5 (same bound as the frozen Scan.py)
sieve = bytearray(b'\x01') * 100001
sieve[0:2] = bytes(2)
for i in range(2, 317):
    if sieve[i]:
        sieve[i * i::i] = bytes((100000 - i * i) // i + 1)
P = [i for i in range(2, 100001) if sieve[i]]


def phi(p, d):
    from functools import cache
    # iterative: Phi_d(x) = prod over e|d (x^e-1)^{mu(d/e)}; use recursion
    def comb(n):
        # return integer Phi_n(x) by dividing
        x = p ** n - 1
        for k in range(1, n):
            if n % k == 0:
                x //= comb(k)
        return x
    return comb(d)


def run(p, e):
    blocks = []
    A = (p ** (e + 1) - 1) // (p - 1)
    small = {}
    for d in range(2, e + 2):
        if (e + 1) % d:
            continue
        x = phi(p, d)
        for r in P:
            while x % r == 0:
                small[r] = small.get(r, 0) + 1
                x //= r
            if x == 1:
                break
        blocks.append((d, x))
    named = prod(r for r, v in small.items() if v % 2)
    return A, named, blocks, small


def main():
    data = json.loads(FR.read_bytes())
    keys = sorted(tuple(map(int, k.split(','))) for k in data['KeyToShards'])
    assert len(keys) == 43
    frozen = {(r['p'], r['e']): r for r in json.loads(
        (H.parents[1] / 'DualKeyBreakthrough2400' / 'Theory' / 'Scan.json').read_bytes())['rows']}
    for p, e in keys:
        A, named, blocks, small = run(p, e)
        desc = []
        for d, x in blocks:
            deg = x.bit_length()
            sq = 'sq' if isqrt(x) ** 2 == x else 'ns'
            desc.append(f'd{d}:{deg}b:{sq}')
        key = (p, e) in frozen
        print(f'{p},{e} A_digits={len(str(A))} named_digits={len(str(named))} '
              f'blocks={len(blocks)} smallprime_multiplicities={sum(1 for v in small.values() if v % 2)} '
              f'frozen_floor={frozen[(p, e)]["new_floor"] if key else "-"} | ' + ' '.join(desc))


if __name__ == '__main__':
    main()
