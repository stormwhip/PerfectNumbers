"""Discovery: peel medium prime factors out of the residual D cofactors."""
import json
import sys
import time
from math import gcd, prod
from pathlib import Path

sys.setrecursionlimit(100000)
R = Path(r'E:\PerfectNumbers\Research')
sys.path[:0] = [str(R / 'AstraFinalAfternoon2400/Seven'),
                str(R / 'AstraFinalAfternoon2400/Propagation'),
                str(Path(__file__).resolve().parent)]
from VerifyForest import child_domain
from Propagation import sigma
import sympy
from sympy.ntheory import ecm

T = 77192844961
HERE = Path(__file__).resolve().parent
OUT = HERE / 'Work' / 'root_bank.json'
RESIDUAL = [1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52, 58,
            60, 66, 72, 78]
FIXED = [29, 2801, 4733, 2127431041]


def cofactor(rows):
    X = prod(p ** h for p, h in rows)
    raw = prod(sigma(p, h) for p, h in rows)
    n = sum(h % 2 for p, h in rows)
    S = raw >> n
    D = S
    pool = prod(p for p, h in rows)
    while (g := gcd(D, pool)) > 1:
        D //= g
    return D


def peel(D, budget=90.0):
    found = {}
    for p in FIXED:
        e = 0
        while D % p == 0:
            D //= p
            e += 1
        if e:
            found[p] = e
    for p in sympy.primerange(3, 2_000_000):
        if p * p > D:
            break
        if D % p == 0:
            e = 0
            while D % p == 0:
                D //= p
                e += 1
            found[p] = e
    t0 = time.time()
    stack = [D] if D > 1 else []
    while stack and time.time() - t0 < budget:
        n = stack.pop()
        if n == 1:
            continue
        if sympy.isprime(n):
            found[int(n)] = found.get(int(n), 0) + 1
            continue
        got = None
        for B1, B2, curves in ((5000, 50000, 60), (20000, 200000, 50),
                               (100000, 1000000, 40)):
            try:
                res = ecm(n, B1=B1, B2=B2, max_curve=curves)
                for v in res:
                    if 1 < v < n:
                        got = int(v)
                        break
            except Exception:
                got = None
            if got is not None or time.time() - t0 >= budget:
                break
        if got is None:
            continue
        stack.extend((got, n // got))
    return found


def main():
    dom, tail = child_domain([(7, 34)], (19,), T)
    bank = {}
    if OUT.exists():
        raw = json.loads(OUT.read_text())
        bank = {int(k): {int(q): int(e) for q, e in v.items()}
                for k, v in raw.items()}
    todo = [int(a) for a in sys.argv[1:]] or RESIDUAL
    for f in todo:
        rows = dom[str(f)]
        D = cofactor(rows)
        t = time.time()
        found = peel(D)
        bank[f] = {int(q): int(e) for q, e in found.items()}
        print('f', f, 'Ddig', len(str(D)), 'roots', sorted(bank[f]),
              'time %.0fs' % (time.time() - t), flush=True)
        OUT.write_text(json.dumps({str(k): {str(q): e for q, e in v.items()}
                                   for k, v in bank.items()}, indent=1))
    print('wrote', OUT, flush=True)


if __name__ == '__main__':
    main()
