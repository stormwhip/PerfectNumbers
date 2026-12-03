"""Exact bounded quotient search for the linear Euler alternative in f=18."""
from fractions import Fraction
from functools import cache
from math import prod
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Profile import A, R, T, S, LIVE
sys.path.insert(0,str(A/'Root1930'/'LeadCells'))
from ExactState import state, O
from ManyTargets import cost

@cache
def wheel():
    return O.primes(1000)

def possible_prime(q):
    return all(q == p or q % p for p in wheel()) and pow(2,q-1,q)==1

def internal(Z, M, q0, cap, window):
    """Return a cap on M²/q for eligible q|Z; zero iff the tested domain is empty."""
    lo = (Z+cap-1)//cap
    hi = Z//q0
    v = (-Z)%M
    a = lo+(v-lo)%M
    if a>hi:
        return Fraction(0), 0, False
    n=(hi-a)//M+1
    if n>window:
        return Fraction(M*M,q0), 0, True
    for c in range(a+(n-1)*M,a-1,-M):
        if Z%c:
            continue
        q=Z//c
        if q%4!=1 or (q+1)%(2*M) or not possible_prime(q):
            continue
        return Fraction(M*M,q), n, False
    return Fraction(0), n, False

def linear(h, owners, window):
    rows={19:30,T:18,S:h}
    assert h in LIVE and h%2==0
    X,out,D=state(rows)
    cap=R.B//X
    # `nl` covers both unnamed nonlinear Euler and every named owner acting
    # as Euler at any affordably admissible height (including height 1).
    raw,nl,oc,loss,gaps=cost(rows,(T,S),owners,details=True)
    Y=T**gaps[0]*S**gaps[1]
    blocks=[R.C.sigma(r,e) for r,e in rows.items()]
    top=max([1,*oc.values()]); ext=cap//D; inside=outside=Fraction(1)
    oldpot=newpot=trials=long=0; remaining=[]
    for j in range(gaps[0]+1):
        for v in range(gaps[1]+1):
            M=T**j*S**v
            q0=max(3,2*M-1); solo=Fraction(M*M,q0)
            old_i=solo if q0<=cap and any(q0*((-Z)%M or M)<=Z for Z in blocks) else 0
            oldpot+=bool(old_i and raw<=R.B*old_i)
            i=Fraction(0)
            if solo>inside and q0<=cap:
                for Z in blocks:
                    w,n,b=internal(Z,M,q0,cap,window)
                    i=max(i,w);trials+=n;long+=b
                inside=max(inside,i)
            else:
                # Compute the same candidate for diagnostics if it could survive the affordability test.
                if old_i and raw<=R.B*old_i:
                    i=max(internal(Z,M,q0,cap,window)[0] for Z in blocks)
            newpot+=bool(i and raw<=R.B*i)
            e=min(solo,Fraction(3*M*M*(Y//M),2*q0*q0)*top) if q0<=ext else 0
            outside=max(outside,e)
            if (i and raw<=R.B*i) or (e and raw<=R.B*e):
                remaining.append([j,v,bool(i and raw<=R.B*i),bool(e and raw<=R.B*e)])
    floor=lambda x:len(str(x.numerator//x.denominator))-1
    return {'h':h,'nonlinear_floor':floor(raw/nl),'linear_internal_floor':floor(raw/inside),
            'linear_exterior_floor':floor(raw/outside),'internal_before':oldpot,'internal_after':newpot,
            'divisions':trials,'fallbacks':long,'surviving_linear_pairs':remaining,
            'closed':raw>R.B*max(nl,inside,outside)}

if __name__=='__main__':
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('h',type=int,nargs='*');p.add_argument('--hints',type=Path)
    p.add_argument('--window',type=int,default=4096)
    p.add_argument('--check',action='store_true')
    args=p.parse_args();assert args.window>=0
    expected={48:(2735,2405,2301),34:(2558,2228,2156),32:(2508,2167,2103),
              28:(2427,2084,2032),26:(2407,2066,2020),24:(2377,2042,1999),
              22:(2359,2017,1971),18:(2301,1962,1931)}
    data=json.loads(Path(__file__).with_name('LinearOwners.json').read_bytes());assert set(map(int,data))==set(expected)
    for h in args.h or expected:
        pool=set(map(int,(args.hints/f'F18_{h}.hints').read_text().split())) if args.hints else set(map(int,data.get(str(h),[])))
        _,_,D=state({19:30,T:18,S:h})
        keep=[r for r in pool if D%r==0 and O.owner_registry()(r)]
        if not args.hints:assert set(keep)==pool
        z=linear(h,keep,args.window)
        if args.check:
            assert not args.hints and args.window==4096
            assert tuple(z[k] for k in ('nonlinear_floor','linear_internal_floor','linear_exterior_floor'))==expected[h]
            assert not z['closed']
            if h==48:
                ranges=((4,43,47),(5,34,47),(6,26,47),(7,18,47),(8,9,47),(9,1,42),
                        (10,0,33),(11,0,25),(12,0,17),(13,0,9),(14,0,0))
                assert z['internal_after']==0
                keep=[[j,v,False,True] for j,a,b in ranges for v in range(a,b+1)]
                assert len(keep)==241 and z['surviving_linear_pairs']==keep
            z.pop('surviving_linear_pairs')
        print(json.dumps(z),flush=True)
