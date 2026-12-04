"""Exact interior linear Euler window projection on the original f18.h34 cell."""
import argparse
from fractions import Fraction
from math import gcd, prod
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path[:0]=[str(C.parent/'D'),str(C)]
from Linear import ratio_data, strip, losses
from Survey import R,O

T=R.T
S=R.SECOND[18]
FIX={19:30,T:18,S:34}
HINTS=(2890091,13299301,34695907,1349274194381)


def crt(x,m,y,n):
    assert gcd(m,n)==1
    return x+m*((y-x)*pow(m,-1,n)%n)


def prog(lo,hi,m,x):
    a=lo+(x-lo)%m
    return a,max(0,(hi-a)//m+1)


def attempt(Z,p,idx,M,qmin,qmax,limit):
    # Every divisor of a peeled nonramified Phi_idx(p) is 1 modulo 2*idx.
    assert idx in (5,7,19,35) and gcd(Z,idx)==1 and gcd(2*idx,M)==1
    # q=1 mod 4 as well as 1 mod idx; M and idx are odd.
    qm=4*idx*M
    qa=crt((-1)%M,M,1,4*idx)
    first_q,nq=prog(qmin,qmax,qm,qa)
    cm=2*idx*M
    ca=crt((-Z)%M,M,1,2*idx)
    first_c,nc=prog((Z+qmax-1)//qmax,Z//qmin,cm,ca)
    if not (nq and nc):return 'empty',0,0
    n=min(nq,nc)
    if n>limit:return 'long',n,0
    candidates=range(first_q,first_q+nq*qm,qm) if nq<=nc else (Z//c for c in range(first_c,first_c+nc*cm,cm) if Z%c==0)
    kept=0
    for q in candidates:
        if qmin<=q<=qmax and Z%q==0 and q%qm==qa and (q+1)%(2*M)==0 and pow(2,q-1,q)==1:
            kept+=1
    return ('open' if kept else 'empty',n,kept)


def parts(owners,D):
    skip=FIX.keys()|owners.keys()
    u=R.C.sigma(S,4); v=R.C.sigma(S,6); all_s=R.C.sigma(S,34)
    w=all_s//(u*v); assert u*v*w==all_s
    ans=[(T,19,strip(R.C.sigma(T,18),skip))]
    ans.extend((S,i,strip(z,skip)) for i,z in ((5,u),(7,v),(35,w)))
    assert prod(z for p,i,z in ans)==strip(D,owners)
    assert all(gcd(x[2],y[2])==1 for i,x in enumerate(ans) for y in ans[i+1:])
    # Only prime divisors of 35 could violate the exact-order argument.
    assert all(Z%q for p,i,Z in ans for q in (5,7,19) if i%q==0)
    return ans


def run(limit=100000, extra=()):
    assert __debug__ and 0<=limit<=100000
    assert R.C.sigma(19,30)==T and all(O.owner_registry()(z) for z in FIX)
    X,D,_,g,k,owners,special,_=ratio_data(FIX,HINTS+tuple(extra))
    assert all(D%r==0 for r in HINTS+tuple(extra))
    L,nl,_,_=losses(T,S,g,k,R.B//X,tuple(set(FIX)|set(owners)),False)
    raw=Fraction(X*T**(2*g)*S**(2*k)*prod(owners.values()),L)
    high=raw/max([1,nl,*[owners[r]/q for r,q in special.items()]])
    assert high>R.B
    blocks=parts(owners,D)
    stats={i:[0,0,0,0,0] for _,i,_ in blocks}; possible={}; baseline=set(); cuts=0
    for j in range(g+1):
        for v in range(k+1):
            M=T**j*S**v;q0=max(3,2*M-1)
            if raw*q0>R.B*M*M:continue
            for p,i,Z in blocks:
                # Interior q has v_q(N)=1, so its compulsory exponent in D
                # is one. Thus q is already in X*D, NOT an extra multiplier.
                upper=min(Z,int(R.B*M*M/raw));
                if q0>upper:continue
                if q0*((-Z)%M or M)>Z:continue
                baseline.add((j,v))
                t,n,left=attempt(Z,p,i,M,q0,upper,limit)
                row=stats[i]; row[0]+=1; row[1]+=t=='empty';row[2]+=t=='long';row[3]+=n if t!='long' else 0;row[4]+=left
                if t!='empty':possible.setdefault((j,v),{})[i]=[t,n,left]
    return dict(cell=[18,34],named_nonlinear_floor=len(str(int(high)))-1,block_floors=[len(str(z))-1 for _,_,z in blocks],
                baseline=len(baseline),remaining=len(possible),excluded=[list(x) for x in sorted(baseline-possible.keys())],
                stats=stats,windows=[[*k,v] for k,v in sorted(possible.items())])

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument('--limit',type=int,default=100000);arg.add_argument('--check',action='store_true');arg.add_argument('--factored',action='store_true');a=arg.parse_args()
    if a.factored:
        from H34FactorScout import authenticate
        factors,reg=authenticate(); inherited=O.owner_registry()
        O.owner_registry=lambda: (lambda p: inherited(p) or reg(p))
        z=run(a.limit,factors); receipt='Interior34FactoredReceipt.json'
    else:z=run(a.limit); receipt='Interior34Receipt.json'
    if a.check:assert json.loads(json.dumps(z))==json.loads((C/receipt).read_bytes())
    print(json.dumps(z,indent=2))
