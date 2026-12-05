"""Exact bounded grouped direct/reciprocal CRT for a last peeled-block emitter."""
import argparse
import json
from functools import cache
from itertools import product
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from D2 import geometry,V,rectangle,square_count
from Scout import x24_data,OWNERS
T=V.K.T


@cache
def divisors(n):return tuple(d for d in range(3,n+1,2) if n%d==0)


@cache
def residues(p,e,j):
    assert p>e+1
    return tuple(r for d in divisors(e+1) if (p-1)%d==0 for r in T.lift(p,d,j))


@cache
def crtsetup(mods):
    M=prod(mods)
    return M,tuple((M//m)*pow(M//m,-1,m) for m in mods)


def scan(targets,k,Z,U,windows,rough_limit,per_class,class_cap,order_pairs=None,detail=False,two_sided=False,fast=False):
    stride=2*k
    rough=next((r for r in range(stride+1,rough_limit,stride) if Z%r==0),rough_limit)
    stat=dict(index=k,rough=rough,coordinates=len(windows),shapes=0,classes=0,divisions=0,guarded=0,oversize=0,divisors=0)
    if class_cap==1:stat['class_demand']=0
    if order_pairs is not None:stat['order_eliminated']=0
    if detail:stat['open_shapes']=[];stat['long_classes']=[];stat['matching_divisors']=[]
    if two_sided:stat['lift_zeros']=0;stat['lift_representatives']=0
    for v,q0 in windows.items():
        active=tuple((p,j) for p,j in zip(targets,v) if j)
        H=prod(p**j for p,j in active); cmod,coeff=crtsetup(tuple(p**j for p,j in active)+(stride,))
        assert cmod==H*stride and gcd(Z,cmod)==1
        pay=U//q0; top=pay//Z
        def endpoints(q):
            localpay=U//q; localtop=localpay//Z
            lo=max(rough,T.root(2*q*H//3,e)+1)
            hi=T.root(localpay,e)
            if lo<=hi:
                hi=min(hi,max((min(T.root(Z,c),T.root(localtop,e-c)) if c<e else T.root(Z,c)
                               for c in range(1,e+1) if lo**c<=Z),default=0))
            return lo,hi
        for e in range(2,pay.bit_length()+1,2):
            if rough**e>pay:break
            ds=divisors(e+1)
            if any(not any((p-1)%d==0 for d in ds) for p,j in active):continue
            lo,hi=endpoints(q0)
            if lo>hi:continue
            if order_pairs is not None:
                qmin=None
                assert q0>e+1
                for M,a,b in order_pairs[v]:
                    if qmin is not None and a>=qmin:continue
                    for d in ds:
                        if gcd(M,d)>1:continue
                        # q=2M*k−1 (k odd), and q divides Phi_d(r), d|q−1.
                        # Because q>e+1, order 1 cannot emit q by LTE.
                        k0=(a+2*M)//(2*M); k0+=(pow(M,-1,d)-k0)%d
                        if not k0%2:k0+=d
                        q=2*M*k0-1
                        if q>b or (qmin is not None and q>=qmin):continue
                        # Phi_d(r) <= (r+1)^phi(d) for all positive r.
                        ph=sum(gcd(i,d)==1 for i in range(1,d))
                        if (hi+1)**ph>=q:qmin=q
                if qmin is None:stat['order_eliminated']+=1;continue
                lo,hi=endpoints(qmin)
            if lo>hi:continue
            stat['shapes']+=1
            opts=tuple(residues(p,e,j) for p,j in active)
            n=prod(map(len,opts))
            if class_cap==1:stat['class_demand']+=n
            if stat['classes']+n>class_cap:
                stat['guarded']+=1
                if detail:stat['open_shapes'].append([list(v),e,n,lo,hi])
                continue
            a,b=(Z+hi-1)//hi,Z//lo
            if fast:
                from CRTBranches import eligible
                rr=eligible(coeff,opts,cmod,lo,hi)
                stat['classes']+=n
            else:
                rr=((coeff[-1]+sum(c*x for c,x in zip(coeff,values)))%cmod for values in product(*opts))
            for r in rr:
                s=lo+(r-lo)%cmod
                n0=max(0,(hi-s)//cmod+1)
                if not fast:stat['classes']+=1
                if n0==0:continue
                if n0>1:
                    u=Z*pow(r,-1,cmod)%cmod
                    t=a+(u-a)%cmod
                    n1=max(0,(b-t)//cmod+1)
                else:n1=n0
                direct=n0<=n1
                l,count=(s,n0) if direct else (t,n1)
                if count>per_class and two_sided:
                    u=Z*pow(r,-1,cmod)%cmod
                    box=rectangle(Z,cmod,r,u,lo,hi)
                    if box is None:
                        stat['lift_zeros']+=1;continue
                    ql,qh,cl,ch=box
                    N,K=(qh-ql)//cmod+1,(ch-cl)//cmod+1
                    if not square_count(Z,ql,cl,cmod,N,K):
                        stat['lift_zeros']+=1;continue
                    direct=N<=K
                    l,count=(ql,N) if direct else (cl,K)
                    if count<=per_class:stat['lift_representatives']+=count
                if count>per_class:
                    stat['oversize']+=1
                    if detail:stat['long_classes'].append([list(v),e,r,lo,hi,count,direct])
                    continue
                for w in range(l,l+count*cmod,cmod):
                    stat['divisions']+=1
                    if Z%w==0:
                        r=w if direct else Z//w
                        if lo<=r<=hi:
                            stat['divisors']+=1
                            if detail:stat['matching_divisors'].append([list(v),e,r])
    return stat


def run(height,orders=False,two_sided=False,class_cap=6_000_000,extra=False,fast=False):
    assert __debug__
    _,B,st,a,named,blocks=x24_data(height,extra)
    ts=tuple(p for p,e in st.exact if p>(B//a.x).bit_length()+1 and a.sigma%p**e)
    z,bounds=geometry(B,dict(st.exact),a,ts,named,blocks)
    ready=not (z['interior'] or z['counts']['named_placement'] or z['counts']['ordinary_placement'][0])
    rec=[]
    if ready:
        for idx,(k,Z) in enumerate(blocks):
            rec.append(scan(ts,k,Z,bounds[idx+1],z['merged'][idx],1_000_001,64,class_cap,
                            z['geometry_order_pairs'][idx] if orders else None,False,two_sided,fast))
    closed=ready and all(not (r['guarded'] or r['oversize'] or r['divisors']) for r in rec)
    return dict(scope=[2,6,2,719850697,24,OWNERS[24],height],geometry_counts=z['counts'],
                ready=ready,closed=closed,scans=rec)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,choices=(2,6));p.add_argument('--check',action='store_true')
    p.add_argument('--orders',action='store_true')
    p.add_argument('--exact-six',action='store_true',help='full deterministic h6 proof with paid 25439 and interval CRT')
    a=p.parse_args()
    if a.exact_six:
        assert a.height==6
        r=run(6,True,True,48_000_000,True,True)
        fn='X24Carrier6ExactReceipt.json'
    else:
        r=run(a.height,a.orders)
        fn=f'X24Carrier{a.height}{"Orders" if a.orders else ""}Receipt.json'
    if a.check:assert r==json.loads(Path(__file__).with_name(fn).read_bytes())
    print(json.dumps(r,sort_keys=True))
