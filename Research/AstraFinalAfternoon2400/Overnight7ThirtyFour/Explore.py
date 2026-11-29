"""Discovery-only exploration of the 21 residual (7,34) first exponents.

Reconstructs the exact first-valuation domain, the exact prefix state for each
residual f, and the compelled support D.  No acceptance claim is made here.
"""
from math import gcd, prod
from pathlib import Path
import sys

R = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'Seven'),
                str(Path(__file__).resolve().parents[1] / 'Propagation')]
from VerifyForest import child_domain          # exact first-valuation domain
from Propagation import sigma, val


T = 77192844961
P = [(7, 34)]
RAW = sigma(7, 34)
assert RAW == 29 * 2801 * 4733 * 2127431041 * T


def state(rows):
    X = prod(p ** h for p, h in rows)
    raw = prod(sigma(p, h) for p, h in rows)
    n = sum(h % 2 for p, h in rows)
    S = raw // 2 ** n
    D = S
    pool = prod(p for p, h in rows)
    while (g := gcd(D, pool)) > 1:
        D //= g
    return X, raw, S, D, n


def main():
    dom, tail = child_domain(P, (19,), T)
    f_all = sorted(int(k) for k in dom)
    print('domain', len(f_all), 'tail', tail, flush=True)
    print('all     ', f_all, flush=True)
    residual = [1, 4, 6, 10, 16, 18, 22, 24, 28, 30, 34, 36, 40, 42, 46, 52,
                58, 60, 66, 72, 78]
    assert set(residual) <= set(f_all) and len(set(f_all) - set(residual)) == 57
    print('residual', residual, len(residual), flush=True)
    for f in residual:
        rows = dom[str(f)]
        X, raw, S, D, n = state(rows)
        base = X * D
        print('f=%2d  Xdig=%4d  Ddig=%4d  basedig=%4d  gap10=%d  n=%d'
              % (f, len(str(X)), len(str(D)), len(str(base)), 2400 - len(str(base)), n),
              flush=True)


if __name__ == '__main__':
    main()
