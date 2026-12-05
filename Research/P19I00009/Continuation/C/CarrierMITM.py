"""Carrier arithmetic in a fresh A namespace; charge MITM work, not virtual classes."""
from itertools import product
from math import gcd,prod
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'A'))
from Carrier import T,crtsetup,divisors,residues,rectangle,square_count
from CRTBranches import eligible


def scan(targets,k,Z,U,paths,work_cap,per_class=64,details=False):
    assert __debug__ and k>1 and gcd(Z,2*k*prod(targets))==1
    assert min(targets)>U.bit_length()+1
    assert all(len(v)==len(targets) for v in paths)
    s=dict(index=k,coordinates=len(paths),shapes=0,order_eliminated=0,
           classes=0,work=0,guarded=0,hit_guard=0,oversize=0,divisors=0,divisions=0,
           lift_zeros=0,eligible=0)
    if details:s['wide']=[]
    rough=next((r for r in range(2*k+1,100001,2*k) if Z%r==0),100001)
    for v in sorted(paths):
        win=paths[v]; q0=min(a for _,a,_ in win)
        active=tuple((p,j) for p,j in zip(targets,v) if j)
        H=prod(p**j for p,j in active)
        m,cs=crtsetup(tuple(p**j for p,j in active)+(2*k,))
        assert m==2*k*H and q0>U.bit_length()+1
        def box(q,e):
            cap=U//q
            lo=max(rough,T.root(2*q*H//3,e)+1)
            hi=T.root(cap,e)
            if lo<=hi:
                # If c<e, at least one prime power remains outside Z, so a
                # zero residual cap makes that valuation split impossible.
                hi=min(hi,max((min(T.root(Z,c),T.root(cap//Z,e-c)) if c<e else T.root(Z,c)
                               for c in range(1,e+1) if lo**c<=Z and (c==e or cap>=Z)),default=0))
            return lo,hi
        for e in range(2,(U//q0).bit_length()+1,2):
            if rough**e>U//q0:break
            ds=divisors(e+1)
            if any(not any((p-1)%d==0 for d in ds) for p,j in active):continue
            lo,hi=box(q0,e)
            if lo>hi:continue
            qmin=None
            for M,a,b in win:
                if qmin is not None and a>=qmin:continue
                for d in ds:
                    if gcd(M,d)>1:continue
                    c=(a+2*M)//(2*M)
                    c+=(pow(M,-1,d)-c)%d
                    if c%2==0:c+=d
                    q=2*M*c-1
                    if q>b or qmin is not None and q>=qmin:continue
                    if (hi+1)**sum(gcd(i,d)==1 for i in range(1,d))>=q:qmin=q
            if qmin is None:
                s['order_eliminated']+=1;continue
            lo,hi=box(qmin,e)
            if lo>hi:continue
            csopts=tuple(residues(p,e,j) for p,j in active)
            s['shapes']+=1
            n=prod(map(len,csopts)); s['classes']+=n
            halves=min(((prod(map(len,csopts[:i])),prod(map(len,csopts[i:]))) for i in range(len(csopts)+1)),key=max)
            charge=n if hi-lo+1>=m or max(halves)>250000 else sum(halves)
            if s['work']+charge>work_cap:
                s['guarded']+=1;continue
            s['work']+=charge
            a,b=(Z+hi-1)//hi,Z//lo
            for r in eligible(cs,csopts,m,lo,hi):
                if s['work']>=work_cap:
                    s['hit_guard']+=1;break
                s['work']+=1; s['eligible']+=1
                fst=lo+(r-lo)%m; n0=1+(hi-fst)//m
                w=Z*pow(r,-1,m)%m; rec=a+(w-a)%m; n1=max(0,1+(b-rec)//m)
                if not n1:continue
                direct=n0<=n1
                l,num=(fst,n0) if direct else (rec,n1)
                if num>per_class:
                    rect=rectangle(Z,m,r,w,lo,hi)
                    if rect is None:
                        s['lift_zeros']+=1;continue
                    L,U0,C,V=rect
                    N,K=1+(U0-L)//m,1+(V-C)//m
                    if not square_count(Z,L,C,m,N,K):
                        s['lift_zeros']+=1;continue
                    direct=N<=K; l,num=(L,N) if direct else (C,K)
                if num>per_class:
                    s['oversize']+=1
                    if details:s['wide'].append([e,list(v),r,lo,hi,Z,m,L,U0,C,V,N,K])
                    continue
                for a0 in range(l,l+num*m,m):
                    s['divisions']+=1
                    if Z%a0==0 and lo<=(a0 if direct else Z//a0)<=hi:s['divisors']+=1
    return s|dict(rough=rough,closed=not any(s[k] for k in ('guarded','hit_guard','oversize','divisors')))


if __name__=='__main__':
    t,k,z,U,paths,cap,*opts=json.load(sys.stdin)
    print(json.dumps(scan(t,k,z,U,{tuple(v):s for v,s in paths},cap,*opts)))
