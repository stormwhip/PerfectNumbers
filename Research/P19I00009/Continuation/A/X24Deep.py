"""Exact deeper anchor-2/x24 price split and terminal projection records."""
import argparse,json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import x24_data,registry,split,OWNERS,sigma,T,admissible_ratio,small_rows
from D2 import geometry
from Carrier import scan

P,Q,R=1499871706587055654567639,2703064314151380546266527,18178585279268203483247259427
HINTS={P:{2:(3,19,151,11467429,1899740815646171396461,11997645044320567),4:(31,41,71,101),
          8:(3,3,19,73,127,151,11467429),10:(11,23,96576123509449,41409905927347),12:(223117649,)},
       Q:{2:(3,103,18178585279268203483247259427,1300751084639458399),4:(31,61,971,3371),
          6:(71,2339),8:(3,3,19,103,181,19801),10:(11,89,2531)},
       R:{2:(3,67,52543,855826270291,36561468193598262443483055076014250489)}}


def axis(prev=None,third=False):
    _,B,st,a,n,b=x24_data(2);scope=[2,6,2,719850697,24,OWNERS[24],2]
    if prev is None:return B,st,a,n,b,P,scope
    e,st,a=next(z for z in split(B,st,a,P) if z[0]==prev); assert e==prev
    n,b=bank(n,b,P,e,a);scope.extend((P,e))
    if not third:return B,st,a,n,b,Q,scope
    e,st,a=next(z for z in split(B,st,a,Q) if z[0]==2);assert e==2
    n,b=bank(n,b,Q,e,a);scope.extend((Q,e))
    return B,st,a,n,b,R,scope


def bank(n,blocks,p,e,c,refine=False):
    f=HINTS[p].get(e,());reg=registry();assert sigma(p,e)%prod(f)==0 and all(reg(q) for q in f)
    if e==2:assert sigma(p,e)==prod(f)
    n={q:T.R.C.valuation(c.d,q) for q in set(n)|set(f)|set(T.O.primes(3000)) if c.d%q==0}
    U=c.d//prod(q**v for q,v in n.items()); add=[(e+1,sigma(p,e))]
    if refine and e==8:
        add=[(3,sigma(p,2)),(9,p**6+p**3+1)];assert prod(Z for _,Z in add)==sigma(p,e)
    b=[(k,gcd(U,Z)) for k,Z in blocks+add]; b=[(k,Z) for k,Z in b if Z>1]
    assert prod(Z for _,Z in b)==U and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(b) for _,W in b[i+1:])
    return n,b


def discount_gate(B,rows,c,n):
    known=set(rows)|n.keys(); literal=B//(c.x*c.d)
    def gate(q,k):
        if q in known or q==5:return False  # explicitly charged or excluded globally
        if c.sigma%27==0:
            if q==7:return False
            if q%7 in (2,4) and (k+1)%3==0:return False
            if q%7==1 and (k+1)%7==0:return False
        if q**k<=literal:return True
        # Any larger discount row must divide the already fixed debt.
        return c.d%q==0
    return gate


def run(prev,selected,third=False):
    B,st,a,n0,b0,p,scope=axis(prev,third); assert a.d%p==0 and registry()(p)
    live=[]; out={}
    for e,ch,c in split(B,st,a,p):
        live.append(e)
        if selected and e not in selected:continue
        if c.sigma%27==0 and c.d%7==0:
            from BanCost import theorem
            assert theorem()
            out[str(e)]=dict(closed=True,local_banned_owner=7,output_v3=T.R.C.valuation(c.sigma,3));continue
        try:n,b=bank(n0,b0,p,e,c)
        except AssertionError:out[str(e)]={'closed':False,'status':'decomposition guard'};continue
        rows=dict(ch.exact);ts=tuple(q for q,k in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k)
        cap=B//(c.x*(c.d//max((Z for _,Z in b),default=1)))
        def net(q,k,ts,gs,rows,y):
            if q not in n:
                v=T.R.C.valuation(c.d,q)
                if k<v or c.x*(c.d//q**v)*q**k>B:return None
            return admissible_ratio(q,k,ts,gs,rows,y)
        old,reg,sm,hi=T.ratio,T.O.owner_registry,T.small_rows,T.high
        T.ratio,T.O.owner_registry=net,registry
        gate=discount_gate(B,rows,c,n) if prev is not None else None
        T.small_rows=lambda ts,gs,k,C:small_rows(T,ts,gs,k,min(cap,C),gate)
        T.high=lambda q,g,C,d,eu:hi(q,g,min(cap,C),d,eu)
        try:r=T.cost(rows,ts,hints=tuple(n))
        finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,sm,hi
        if r is None:
            bad=sorted(q for q in n if not any(split(B,ch,c,q)))
            z=dict(closed=bool(bad),impossible_owners=bad)
        else:z=dict(closed=min(r[:2])>B,floors=[len(str(int(v)))-1 for v in r[:2]])
        out[str(e)]=z;print(e,z,file=sys.stderr,flush=True)
    return dict(scope=scope,owner=p,live=live,results=out,open=[e for e in live if not out.get(str(e),{}).get('closed')])


def crt(prev,e,cap,third=False):
    B,st,a,n,b,p,scope=axis(prev,third); assert a.d%p==0 and registry()(p)
    _,st,c=next(z for z in split(B,st,a,p) if z[0]==e)
    n,b=bank(n,b,p,e,c,True)
    assert all(gcd(k,Z)==1 and k in (3,5,7,9,11,13,17,25) for k,Z in b) and not st.euler
    ts=tuple(q for q,k in st.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k)
    rows=dict(st.exact)
    z,U=geometry(B,rows,c,ts,n,b,discount_gate(B,rows,c,n))
    ready=not(z['interior'] or z['counts']['named_placement'] or z['counts']['ordinary_placement'][0])
    ss=[scan(ts,k,Z,U[i+1],z['merged'][i],1_000_001,128,cap,z['geometry_order_pairs'][i],False,True,True) for i,(k,Z) in enumerate(b)] if ready else []
    return dict(scope=scope+[p,e],ready=ready,geometry_counts=z['counts'],scans=ss,
                closed=ready and all(not(t['guarded'] or t['oversize'] or t['divisors']) for t in ss))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--second',type=int);p.add_argument('--height',type=int,nargs='*',default=[])
    p.add_argument('--crt',type=int);p.add_argument('--classes',type=int,default=1);p.add_argument('--check',action='store_true')
    p.add_argument('--third',action='store_true')
    a=p.parse_args();assert 1<=a.classes<=50_000_000 and (not a.third or a.second in (2,4))
    r=crt(a.second,a.crt,a.classes,a.third) if a.crt else run(a.second,a.height,a.third)
    if a.check:
        assert not a.third and a.second in (None,2,4) and not a.height and a.classes==1
        if a.crt:
            assert a.second in (2,4) and a.crt in (2,4)
            f=f'X24DeepSecond{a.second}CRT{a.crt}Receipt.json'
        else:f='X24DeepSplitReceipt.json' if a.second is None else f'X24DeepSecond{a.second}SplitReceipt.json'
        assert r==json.loads(Path(__file__).with_name(f).read_bytes())
    print(json.dumps(r,sort_keys=True))
