"""Rebuild Gemini's three finite QR candidate counts; not a proof-tree benchmark."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Kernel import cyclotomic, jacobi, primes_to, progression, remove

CASES = [(16148168401, 13), (5229043, 5), (243270318891483838103593381595151809701, 13)]
EXPECTED = [(122, 1, 104, 24981), (25, 7, 40, 24965), (461, 5, 104, 25038)]


def census(p, i):
    a = dict(cyclotomic(p, i))[i]
    for r in primes_to(100000):
        a, _ = remove(a, r)
    k, step = progression(a, i, 100000)
    return len(str(a)), a % 8, step, sum(jacobi(p, k+step*t) == 1 for t in range(50000))


if __name__ == '__main__':
    rows = [census(p, i) for p, i in CASES]
    if rows != EXPECTED:
        raise SystemExit(f'changed geometric census: {rows}')
    for (p, i), row in zip(CASES, rows):
        print(p, i, row)
