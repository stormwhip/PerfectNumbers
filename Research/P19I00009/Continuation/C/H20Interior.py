"""Tight CRT/reciprocal screen for the h20 double-square interior Euler role."""
from argparse import ArgumentParser
from functools import cache
from hashlib import sha256
from itertools import product
from fractions import Fraction as F
from math import gcd,lcm,prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from DoubleSupport import CASES,O,S,T,SIG,VP,PrimeRegistry,factors,prime,scope,support
from H16SquareRoles import P as P16,R as R16
from Scope import state
from Axis import B,parts,parity
from ManyTargets import cost
from BigPrime import prime64
sys.path.insert(0,str(HERE.parents[1]/'G'))
from X36Interior import crt,rectangle,square_count


def context(h=20):
    assert __debug__ and h in (*CASES,16)
    if h==16:
        p=q=P16; peel=(R16,); extra=(); rows=scope(h)|{p:2}
        book=lambda _:False
        assert prime(R16) and SIG(p,2)%R16==0
    else:
        p,q,peel,extra=CASES[h]; rows=scope(h)|{p:2,q:2}
        book=PrimeRegistry(json.loads((HERE/f'H{h}SquarePrimes.json').read_bytes()))
        assert SIG(p,2)==prod(peel) and q in peel
    @cache
    def auth(r):return book(r) or prime(r)
    assert auth(p) and SIG(S,h)%p==0
    assert all(auth(r) and SIG(q,2)%r==0 for r in extra)
    old=O.owner_registry; O.owner_registry=lambda:auth
    try:
        X,out,D=state(rows)
        hints=tuple(r for r in set(factors(h))|set(peel)|set(extra)|set(O.primes(3000)) if D%r==0)
        banned=support(rows,hints,auth)['absent_bases']; assert banned=={14:[5,7,17],16:[],20:[5,7]}[h]
        ts=(T,S,q); g=tuple(rows[r]-VP(out,r) for r in ts)
        raw,_,oc,_,cg=cost(rows,ts,hints,details=True)
        assert tuple(cg)==g and set(oc)==set(hints)
        ext=B//(X*D); J=1
        for r,c0 in ((r,VP(D,r)) for r in hints):
            z=[]
            for e in range(c0+c0%2,c0+ext.bit_length()+1,2):
                w=r**e
                if w//r**c0>ext:break
                a=SIG(r,e)
                if gcd(a,prod(banned))>1 or any(VP(a,k)+VP(out,k)>v for k,v in rows.items()):continue
                m=prod(k**VP(a,k) for k in ts)
                z.append((F(w,m*m),w//r**c0))
            assert z
            raw*=min(f for f,_ in z)/oc[r]; J*=min(w for _,w in z)
    finally:O.owner_registry=old
    blocks=[]
    for Z in parts(rows,dict.fromkeys(hints),D):
        d=next((e+1 for r,e in rows.items() if e%2==0 and prime64(e+1) and Z%(e+1) and SIG(r,e)%Z==0),1)
        blocks.append((d,Z,parity(Z)))
    key=[18,h,p,2] if h==16 else [18,h,p,2,q,2]
    return key,X,D,raw,J,ts,g,blocks


def run(scan=50000,h=20):
    assert 0<=scan<=100000
    key,X,D,raw,J,ts,g,blocks=context(h)
    M0=prod(z for _,_,z in blocks); pending=[]; stats=[]
    for d,Z,z in blocks:
        a=dict(index=d,rough_rectangles=0,empty_congruence=0,empty_product=0,empty_divisor=0,divisions=0,remaining=0)
        if z==1 or X*D*J*(M0//z)>B:
            stats.append(a);continue
        k=lcm(4,2*d)
        for v in product(*(range(e+1) for e in g)):
            M=prod(r**n for r,n in zip(ts,v)); lo=max(5,2*M-1); hi=min(Z,int(F(B*M*M,raw)))
            if lo>hi:continue
            a['rough_rectangles']+=1
            # If q divides the nonramified index d block, q and its
            # complement are 1 mod d; complement is Z mod 4 because q=1 mod4.
            rr=crt(-1,M,1,k); cc=crt(-Z,M,Z,k); mm=lcm(M,k)
            box=rectangle(Z,mm,rr,cc,lo,hi) if rr is not None and cc is not None else None
            if box is None:
                a['empty_congruence']+=1;continue
            l,u,c,C=box; n=1+(u-l)//mm; t=1+(C-c)//mm
            if not square_count(Z,l,c,mm,n,t):
                a['empty_product']+=1;continue
            checked=min(n,t)
            if checked<=scan:
                a['divisions']+=checked
                it=range(l,u+1,mm) if n<=t else (Z//y for y in range(c,C+1,mm) if Z%y==0)
                if not any(l<=r<=u and Z%r==0 and Z%(r*r) and tuple(VP((r+1)//2,k) for k in ts)==v and pow(2,r-1,r)==1 for r in it):
                    a['empty_divisor']+=1;continue
            a['remaining']+=1; pending.append([d,list(v),*box,mm])
        stats.append(a)
    return dict(scope=key,role='interior_unnamed_linear_euler',scan=scan,blocks=stats,
                remaining=len(pending),closed_interior=not pending,whole_scope_closed=False,
                residual_sha256=sha256(json.dumps(pending,separators=(',',':')).encode()).hexdigest())


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('height',type=int,nargs='?',choices=(14,16,20),default=20)
    ap.add_argument('--scan',type=int,default=50000)
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    out=run(a.scan,a.height)
    if a.check:assert out==json.loads((HERE/f'H{a.height}InteriorReceipt.json').read_bytes())
    print(json.dumps(out,indent=2))
