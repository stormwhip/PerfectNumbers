"""Finite split of the old x2 height-eight weak leaf by a new named factor."""
import argparse
import json
from fractions import Fraction
from math import gcd, prod
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CORE = run_path(str(HERE/'X2Return.py'))
B, BANS, ROWS, P, Q, W, sigma, val, prime, return_bound = (
    CORE[k] for k in ('B', 'BANS', 'ROWS', 'P', 'Q', 'W', 'sigma', 'val', 'prime', 'return_bound'))
C = 137347858430697640697523969553154542865995652822321833
OWNER = 93518317
HINTS = tuple(sorted(set(CORE['CORE']['HINTS']) | {229, 577, 2473, 22669, 1437193, 865364749}))
SCOPE = [2,6,2,719850697,2,P,8,C,2]


def state(rows):
    X = prod(p**e for p,e in rows.items())
    O = prod(sigma(p,e) for p,e in rows.items())
    assert sum(e%2 for e in rows.values()) <= 1 and val(O,2) == sum(e%2 for e in rows.values())
    if O%2 == 0:
        O //= 2
    D = O//gcd(O,X)
    return X,O,D


def floor(rows,hints):
    X,O,D = state(rows)
    if any(O%p == 0 for p in BANS) or any(val(O,p)>e for p,e in rows.items()):
        return 'fixed_output'
    M = X*D
    if M > B:
        return 'input_output_mass'
    fixed_euler = any(e%2 for e in rows.values())
    small = tuple(p for p in hints if D%p == 0)
    abundancy = Fraction(O*(2 if fixed_euler else 1), X)
    even, odd = {}, {}
    for p in small:
        c = val(D,p)
        least_index = None
        for h in range(c,5031):
            if M*p**(h-c) > B:
                break
            if h%2 and (fixed_euler or p%4 != 1 or h%4 != 1):
                continue
            if p in (odd if h%2 else even):
                continue
            S = sigma(p,h)
            if any(S%b == 0 for b in BANS) or any(val(O,t)+val(S,t)>j for t,j in rows.items()):
                continue
            (odd if h%2 else even)[p] = p**(h-c)
            if least_index is None:
                least_index = h
            if p in even and (fixed_euler or p%4 != 1 or p in odd):
                break
        if least_index is not None:
            abundancy *= Fraction(sigma(p,least_index),p**least_index)
    if abundancy > 2:
        return 'abundance'
    # One shared Euler slot, including the possibility that none of these hints uses it.
    minima = [M*prod((odd if p==s else even).get(p,B+1) for p in small)
              for s in (None,*odd)]
    if min(minima) > B:
        return 'mandatory_product'
    if fixed_euler and val(O,W) < rows[W] and return_bound(rows,W)['closed']:
        return 'fixed_euler_w_return'
    return None


def replay():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    assert all(prime(p) for p in (*HINTS,OWNER))
    assert sigma(P,8)%C == 0
    assert sigma(C,2) == 3*229*OWNER*293623198220010853458188741456953199925847926810871326535292236176478306211522094177710325356137
    # C is the historically certified exact row of the old leaf; only smaller
    # newly used factors are re-certified here. No cofactor status is assumed.
    rows = {p:e for p,e in ROWS.items() if p!=Q}
    rows.update({P:8,C:2})
    X,O,D = state(rows)
    assert OWNER not in rows and D%OWNER == 0 and 3**5031 > B
    c = val(D,OWNER)
    closed, remaining, parity = {}, [], []
    for h in range(c,5031):
        if X*D*OWNER**(h-c) > B:
            break
        if h%2 and (OWNER%4 != 1 or h%4 != 1):
            parity.append(h)
            continue
        cut = floor({**rows, OWNER:h}, HINTS)
        if cut:
            closed[h] = cut
        else:
            remaining.append(h)
    return {'scope':SCOPE,'owner':OWNER,'first_unaffordable':h,'parity_excluded':parity,
            'closed_heights':closed,'remaining':remaining,'whole_height_closed':not remaining}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true')
    mode.add_argument('--check',action='store_true')
    args = parser.parse_args()
    buf = (json.dumps(replay(),indent=2,sort_keys=True)+'\n').encode('ascii')
    path = HERE/'X2HeightEightReceipt.json'
    if args.write:
        path.write_bytes(buf)
    if args.check:
        assert path.read_bytes() == buf
    print(buf.decode('ascii'),end='')
