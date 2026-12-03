"""Exact residual profile for (19,30), f=18; not a cell-closure checker."""
from collections import defaultdict
from math import gcd, isqrt
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
A = HERE.parents[1] / 'Dec04Frontier2400'
sys.path.insert(0, str(A / 'Root1930'))
import Replay as R

# Frozen second-cell coverage: the older receipt minus the audited, exact sets.
REMOVED = {
    'paired price': {33, 37, 60, 66, 70, 72, 78, 84, 88, 100},
    'named owners': {25, 40, 42, 46, 58},
    'forced owner splits': {30, 36, 50, 52, 54},
    'forest': {21},
}
LIVE = (1, 2, 4, 6, 8, 9, 10, 12, 13, 14, 16, 18, 20, 22, 24, 26, 28, 32, 34, 48)
T, S = R.T, R.SECOND[18]

def primes(n):
    return [p for p in range(3, n+1, 2) if all(p % d for d in range(3, isqrt(p)+1, 2))]

def source_cells():
    receipt = json.loads((R.HERE / 'Receipt.jsonl').read_text().splitlines()[-1])
    old = set(receipt['open_seconds']['18'])
    closed = set.union(*REMOVED.values())
    assert len(old) == 41 and len(closed) == sum(map(len, REMOVED.values())) == 21
    assert closed <= old and tuple(sorted(old - closed)) == LIVE
    return LIVE

def factors(n):
    ds = [d for d in range(1, isqrt(n)+1) if n % d == 0]
    return sorted(set(ds + [n//d for d in ds]))

def profile():
    small = primes(3000)
    clusters = defaultdict(list)
    out = []
    for h in source_cells():
        x = 19**30 * T**18 * S**h
        z = T * R.C.sigma(T,18) * R.C.sigma(S,h)
        z //= gcd(z, 2)
        d = z // gcd(z,x)
        hs = [k for k in factors(h+1) if k != 1]
        label = 'fixed Euler' if h % 2 else 'composite odd sigma index' if len(hs)>1 else 'prime odd sigma index'
        clusters[label].append(h)
        owners = [[r, R.C.valuation(d,r)] for r in small if d % r == 0]
        if d % 206803 == 0:
            owners.append([206803,R.C.valuation(d,206803)])
        out.append(dict(h=h, sigma_indices=hs, V_T=18-R.C.valuation(z,T), V_S=h-R.C.valuation(z,S),
                        mandatory_owners=owners, free_floor_digits=len(str(R.B//(x*d)))-1))
    return dict(clusters=clusters, cells=out)

if __name__ == '__main__':
    assert __debug__
    print(json.dumps(profile(), indent=2))
