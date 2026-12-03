"""Independent interior linear-Euler screen for the original h6 x36 triple."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import gcd, lcm, prod
from pathlib import Path
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Rebuild import A, B, HERE, P, Q, T, arithmetic, sigma, value, vp


def crt(a, m, b, n):
    g = gcd(m, n)
    if (b-a) % g:
        return None
    return (a + m * (((b-a)//g) * pow(m//g, -1, n//g) % (n//g))) % lcm(m, n)


def floors(n, m, a, b):
    """Sum floor((a*i+b)/m), for 0 <= i < n, including signed b."""
    s = 0
    while n:
        q, a = divmod(a, m)
        r, b = divmod(b, m)
        s += q*n*(n-1)//2 + r*n
        y = a*n+b
        if y < m:
            return s
        n, b = divmod(y, m)
        m, a = a, m
    return s


def square_count(Z, lo, cl, m, n, k):
    delta, rem = divmod(Z-lo*cl, m)
    assert not rem and gcd(lo, m) == 1
    inv = pow(lo, -1, m)
    a, b = -cl*inv % m, delta*inv % m
    # Counts all 0 <= y < k in the residue class, even if k > m.
    hits = floors(n, m, a, b) - floors(n, m, a, b-k)
    assert 0 <= hits <= n*((k+m-1)//m)
    return hits


def rectangle(Z, m, r, c, low, high):
    lo = low + (r-low) % m
    hi = min(high, Z//(c or m))
    hi -= (hi-r) % m
    if lo > hi:
        return None
    for _ in range(4):
        a, b = (Z+hi-1)//hi, Z//lo
        cl, ch = a+(c-a)%m, b-(b-c)%m
        if cl > ch:
            return None
        a, b = (Z+ch-1)//ch, Z//cl
        lo, hi = max(lo, a+(r-a)%m), min(hi, b-(b-r)%m)
        if lo > hi:
            return None
    return lo, hi, cl, ch


def run():
    assert __debug__
    pivot = 719850697
    overlay = value(P/'H6Overlay2Receipt.json')['remaining']
    expected_pivot, hs = overlay['2']
    assert expected_pivot == pivot and 36 in hs
    fixed = {19:30, T:2, Q[2]:6, A:2, pivot:36}
    rows = tuple(fixed.items())
    targets = (pivot, A, T, Q[2])
    reg = runpy.run_path(str(P/'Leaves.py'))['registry']()
    assert all(reg(p) and e%2 == 0 for p,e in rows)
    assert sigma(19,30) == T and sigma(T,2)%Q[2] == sigma(Q[2],6)%A == sigma(A,2)%pivot == 0
    X, out, D, live = arithmetic(rows)
    assert live
    gs = tuple(fixed[p]-vp(out,p) for p in targets)
    assert gs == (35,1,1,5)
    sys.path.insert(0, str(P))
    from BanCost import T as price, admissible_ratio, theorem
    assert theorem() and price.state(fixed) == (X,out,D)
    old, registry = price.ratio, price.O.owner_registry
    price.ratio = admissible_ratio
    price.O.owner_registry = lambda: reg
    try:
        raw, _, owners, _, checked = price.cost(fixed, targets, hints=(181,499,15901,38167,38239,418699,223,2887,12211,4178633), details=True)
    finally:
        price.ratio, price.O.owner_registry = old, registry
    assert tuple(checked) == gs and len(owners) == 13
    left = D//prod(p**vp(D,p) for p in owners)
    blocks = [(d,gcd(sigma(p,d-1),left)) for p,d in [(Q[2],7),(pivot,37)]]
    assert all(reg(d) and Z>1 and Z%d for d,Z in blocks)
    assert prod(Z for _,Z in blocks) == left and gcd(*(Z for _,Z in blocks)) == 1
    powers = [[p**j for j in range(g+1)] for p,g in zip(targets,gs)]
    stats = {d:Counter() for d,_ in blocks}
    residual = []
    for ids in product(*(range(g+1) for g in gs)):
        M = prod(p[j] for p,j in zip(powers,ids))
        low = max(5,2*M-1)
        high = B*M*M*raw.denominator//raw.numerator
        if low > high:
            continue
        for d,Z in blocks:
            s = stats[d]
            # A prime interior Euler q occurs to valuation 1 in exactly one
            # block, and q | Phi_d(p) with q != d implies ord_q(p)=d.
            A0 = lcm(4,2*d)
            m = lcm(M,A0)
            r,c = crt(-1,M,1,A0), crt(-Z,M,Z,A0)
            if r is None or c is None:
                continue
            s['congruences'] += 1
            box = rectangle(Z,m,r,c,low,high)
            if box is None:
                continue
            s['boxes'] += 1
            lo,hi,cl,ch = box
            assert 0<lo<=hi and 0<cl<=ch and (hi-lo)%m == (ch-cl)%m == 0
            n,k = (hi-lo)//m+1,(ch-cl)//m+1
            if square_count(Z,lo,cl,m,n,k) == 0:
                s['square_zero'] += 1
                continue
            if min(n,k) <= 10000:
                cand = range(lo,hi+1,m) if n<=k else (Z//u for u in range(cl,ch+1,m) if Z%u==0)
                if not any(lo<=q<=hi and Z%q==0 and Z%(q*q) for q in cand):
                    s['direct_zero'] += 1
                    continue
            residual.append([d,list(ids),lo,hi,cl,ch,m])
    digest = sha256(json.dumps(residual,separators=(',',':')).encode()).hexdigest()
    result = dict(scope=[2,6,2,pivot,36], role='unnamed interior linear Euler', gaps=list(gs),
                  blocks=[dict(index=d,**stats[d],remaining=sum(r[0]==d for r in residual)) for d,_ in blocks],
                  residual_sha256=digest, remaining=len(residual), whole_triple_closed=False)
    return result,residual


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--windows', action='store_true')
    args = parser.parse_args()
    receipt, windows = run()
    if args.check:
        assert receipt == value(HERE/'X36InteriorReceipt.json')
    print(json.dumps(dict(receipt, windows=windows) if args.windows else receipt,sort_keys=True))
