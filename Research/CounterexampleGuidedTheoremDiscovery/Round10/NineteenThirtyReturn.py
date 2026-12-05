"""Probe additive exact return floors on canonical (19,30), cell (12,42)."""
import argparse
import json
from math import gcd, prod
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]/'P19I00009'/'Continuation'/'F'
sys.path.insert(0,str(BASE))
from H42FourthPowerLow import D

Z = run_path(str(HERE.parent/'Round3'/'X2Return.py'))
B, sigma, val, least, order_roots, lift = (Z[k] for k in ('B','sigma','val','least','order_roots','lift'))


def state(rows):
    euler = sum(e%2 for e in rows.values())
    if euler > 1 or any(e%2 and (p%4 != 1 or e%4 != 1) for p,e in rows.items()):
        raise ValueError('invalid exact row parity')
    X = prod(p**e for p,e in rows.items())
    O = prod(sigma(p,e) for p,e in rows.items()) >> euler
    D = O//gcd(X,O)
    return X,O,D,euler,{p:e-val(O,p) for p,e in rows.items()}


def floor(rows, q, banned=()):
    X,O,D,euler,need = state(rows)
    if X*D>B or min(need.values())<0 or any(O%p == 0 for p in banned):
        return B+1
    quota = need[q]
    assert q > 5031 and quota > 0 and 3**5031 > B
    normal = [{} for _ in range(quota+1)]
    special = [{} for _ in range(quota+1)]
    # Do not strip a compatible column unless a chosen d can emit it.
    # A compatible column can be stripped only up to its total (global) deficit.
    cols = [p for p in rows if p != q and need[p]]
    blocked = {1,*rows,*banned}
    for d in range(2,5032):
        if (q-1)%d or d%4==0 or (euler and d%2==0):
            continue
        roots = order_roots(q,d)
        phi = len(roots)
        for k in range(1,quota+1):
            mod = q**k
            rr = []
            for s in roots:
                a = s if s%2 else s+mod
                while a in blocked or (d%2==0 and a%4!=1):
                    a += 2*mod
                rr.append(a)
            r = min(rr)
            if X*r**(d-1)>B:
                break
            # For d=2, Phi_2(r)=r+1; the same lower bound (r-1)^phi holds.
            value = ((r-1)**phi+mod-1)//mod
            prices = special if d%2==0 else normal
            mask = sum(1<<i for i,p in enumerate(cols) if d%p==0 or gcd(d,p-1)>1)
            prices[k][mask] = min(prices[k].get(mask,value),value)
            roots = lift(roots,q,d,mod)
    gp = [{(0,0):1}]+[{} for _ in range(quota)]
    for a in range(1,quota+1):
        for k in range(1,a+1):
            for (mask,used),old in gp[a-k].items():
                for eu,prices in enumerate((normal,special)):
                    if used+eu>1:
                        continue
                    for m,v in prices[k].items():
                        key = (mask|m,used+eu)
                        value = old*v
                        gp[a][key] = min(gp[a].get(key,value),value)
    return min((X*max(D,D*c//prod(p**need[p] for i,p in enumerate(cols) if mask>>i&1))
                for (mask,_),c in gp[-1].items()), default=B+1)


def profile(rows):
    X,O,D,_,need = state(rows)
    return {'base_bits':(X*D).bit_length(),
            'targets':[(str(p), e, f.bit_length(), f>B) for p,e in need.items() if e>0 and p>5031
                       for f in [floor(rows,p)]]}


def initial():
    bins = []
    r,s,h,p = D.setup()
    p2 = 12462616249229936551
    for e in (1,5,8,9,10,12):
        bins.append(([*s,p,e],{**r,p:e}))
    bins.append(([*s,p,2,p2,6],{**r,p:2,p2:6}))
    r = D.K.seed(42)
    a,b = 2879327920921,854308671269
    for e in (1,2,4,5,6,8,9,10):
        bins.append(([12,42,a,10,b,e],{**r,a:10,b:e}))
    return bins


def replay():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    from H42TenUpper import K
    from Roles import known
    from fractions import Fraction
    root_a, root_b, nested = 2879327920921,854308671269,11514856938241
    by_scope = {tuple(s):r for s,r in initial()}
    a = (12,42,root_a,10,root_b)
    b = (12,42,root_a,2,58777774029199,2,nested)
    inputs = {
        (*a,1): (3,5,28476955709),
        (*a,5): (3,5,7,97,139,646981,4050847,4024507,40043070799,28476955709,32045068129),
        (*b,9): (5,7,11,41,71,113,881,3433,132071,80911,2120207,913460491),
    }
    certificates = []
    X2prime = Z['prime']
    for scope,hints in inputs.items():
        rows = by_scope[scope]
        p,e = scope[-2:]
        assert all(X2prime(t) and sigma(p,e)%t==0 for t in hints)
        reg = K.H.O.owner_registry()
        assert all(reg(t) for t in rows)
        assert K.H.F.E.split({t:h for t,h in rows.items() if t!=p},p).count(e)==1
        X,O,D,eu,_ = state(rows)
        assert eu == 1
        candidates = known(rows,D,(*K.H.F.HINTS,*hints,11,2663))
        assert all(reg(t) or (t in hints and X2prime(t)) for t in candidates)
        lower = Fraction(2*O,X)
        forced = []
        for t in candidates:
            assert t not in rows and D%t == 0
            v = val(D,t)
            h = v+v%2
            lower *= Fraction(sigma(t,h),t**h)
            forced.append([t,h])
        assert lower > 2
        certificates.append({'scope':scope,'rule':'abundance','forced':forced,
                             'positive_numerator_gap':str(lower.numerator-2*lower.denominator)})
    scope = (*a,9)
    rows = by_scope[scope]
    assert K.H.O.owner_registry()(root_b) and val(state(rows)[1],root_b)==1
    f = floor(rows,root_b)
    assert f > B
    certificates.append({'scope':scope,'rule':'return_partition','lower_bits':f.bit_length(),
                         'budget_bits':B.bit_length(),'return_quota':8})
    return {'key':[19,30],'cell':[12,42], 'closed_exact_leaves':certificates,
            'remaining_under_primary_ten': [2,4,6,8,10],
            'remaining_under_third_owner_after_two_squares': [1,2,5,8,10,12],
            'whole_cell_closed':False,'whole_key_closed':False}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true')
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--profile',action='store_true')
    args = parser.parse_args()
    if args.profile:
        for scope,rows in initial():
            print(json.dumps({'scope':scope,**profile(rows)}),flush=True)
    else:
        buf = (json.dumps(replay(),indent=2,sort_keys=True)+'\n').encode('ascii')
        path = HERE/'NineteenThirtyReturnReceipt.json'
        if args.write:
            path.write_bytes(buf)
        if args.check:
            assert path.read_bytes() == buf
        print(buf.decode('ascii'),end='')
