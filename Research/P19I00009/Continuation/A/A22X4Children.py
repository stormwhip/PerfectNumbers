"""First low second-owner spectra for the exact anchor22/47^4 partition."""
import argparse
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from A22Low import data,registry,sigma,split,T,admissible_ratio,small_rows,screen_fresh
from D2 import geometry
from Carrier import scan

OWNER={2:16445251,6:11308138092116251,8:457751418995053}
HINTS={2:{6:(19780764151437242834077123341417285963162757,),10:(124511049521,),12:(859,2341)},
       6:{2:(3,13,19,151,349,3274625387196195942096067),6:(7,43,71)},
       8:{1:(2,3209,71323063103),2:(3,37,73,1129,22904436818825756801449),
          4:(41,211,281,281,281,2161,108402904150506278521706763296553631,58711,16631),6:(7,43)}}
FULL={(2,6),(6,2),(8,1),(8,2),(8,4)}


def child(h,e,st,c,named,geom=False):
    p=OWNER[h];hs=HINTS[h].get(e,());reg=registry()
    z=sigma(p,e);assert z%prod(hs)==0 and all(reg(r) for r in hs)
    if (h,e) in FULL:assert prod(hs)==z
    ns=named.keys()|set(hs)|set(T.O.primes(3000));named={q:T.R.C.valuation(c.d,q) for q in ns if c.d%q==0}
    assert all(reg(q) for q in named)
    D=c.d//prod(q**v for q,v in named.items());blocks=[]
    for q,k in st.exact:
        if geom:
            assert k%2==0
            rem={1:q-1}
            for d in (d for d in range(2,k+2) if (k+1)%d==0):
                z,r=divmod(q**d-1,prod(Z for i,Z in rem.items() if d%i==0));assert not r
                rem[d]=z
            assert prod(rem.values())==(q-1)*sigma(q,k)
            vals=tuple((d,Z) for d,Z in rem.items() if d>1)
        else:vals=((k+1,sigma(q,k)),)
        for d,Z in vals:
            W=gcd(Z,D)
            if W>1:blocks.append((d,W))
    assert prod(Z for _,Z in blocks)==D and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return named,blocks


def run(h,selected):
    _,B,st,a,n0,_=data(4,h);p=OWNER[h];scope=[2,6,22,47,4,14621,h];out={};live=[]
    assert a.d%p==0 and registry()(p)
    for e,ch,c in split(B,st,a,p):
        live.append(e)
        if selected and e not in selected:continue
        try:n,blocks=child(h,e,ch,c,n0)
        except AssertionError:
            out[str(e)]=dict(closed=False,status='decomposition guard');continue
        rows=dict(ch.exact);ts=tuple(q for q,k in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k)
        cap=B//(c.x*(c.d//max((Z for _,Z in blocks),default=1)))
        def net(q,e,ts,gs,rows,out):
            if q not in n:
                v=T.R.C.valuation(c.d,q)
                if e<v or c.x*(c.d//q**v)*q**e>B:return None
            z=sigma(q,e)
            if q in (7,17,23,29) or gcd(z,7*17*23*29)>1 or out*z%27==0:return None
            return admissible_ratio(q,e,ts,gs,rows,out)
        old,reg,small,high=T.ratio,T.O.owner_registry,T.small_rows,T.high
        T.ratio,T.O.owner_registry=net,registry
        T.small_rows=lambda ts,gs,e,C:small_rows(T,ts,gs,e,min(cap,C))
        T.high=lambda q,g,C,d,eu:high(q,g,min(cap,C),d,eu)
        try:r=T.cost(rows,ts,hints=tuple(n))
        finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,small,high
        if r is None:
            bad=sorted(q for q in n if not any(split(B,ch,c,q)))
            z=dict(closed=bool(bad),impossible_owners=bad)
        else:z=dict(closed=min(r[:2])>B,floors=[len(str(int(v)))-1 for v in r[:2]])
        out[str(e)]=z;print(e,z,flush=True,file=sys.stderr)
    return dict(scope=scope,owner=p,live=live,results=out,open=[e for e in live if not out.get(str(e),{}).get('closed')])


def crt(h,e,limit):
    _,B,st,a,n0,_=data(4,h);p=OWNER[h];assert a.d%p==0 and registry()(p)
    _,st,c=next(v for v in split(B,st,a,p) if v[0]==e)
    n,blocks=child(h,e,st,c,n0,True)
    assert all(gcd(d,Z)==1 for d,Z in blocks)
    ts=tuple(q for q,k in st.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k)
    z,b=geometry(B,dict(st.exact),c,ts,n,blocks)
    f=screen_fresh(ts,dict(st.exact),c.d,b[0],z['fresh_order_pairs']) if z['counts']['ordinary_placement'][0] else None
    ready=not(z['interior'] or z['counts']['named_placement'] or f and any(f[k] for k in ('unresolved','match','guard')))
    s=[scan(ts,d,Z,b[j+1],z['merged'][j],1_000_001,128,limit,z['geometry_order_pairs'][j],False,True)
       for j,(d,Z) in enumerate(blocks)] if ready else []
    return dict(scope=[2,6,22,47,4,14621,h,p,e],geometry_counts=z['counts'],fresh=f,ready=ready,scans=s,
                closed=ready and all(not(r['guarded'] or r['oversize'] or r['divisors']) for r in s))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('parent',type=int,choices=tuple(OWNER));p.add_argument('heights',type=int,nargs='*')
    p.add_argument('--crt',type=int);p.add_argument('--classes',type=int);p.add_argument('--check',action='store_true');a=p.parse_args()
    bound=11_100_000 if (a.parent,a.crt)==(2,6) else 1
    cap=bound if a.classes is None else a.classes
    assert 1<=cap<=12_000_000
    r=crt(a.parent,a.crt,cap) if a.crt else run(a.parent,a.heights)
    if a.check:
        assert cap==bound and not a.heights
        fn=f'Anchor22X4Child{a.parent}'+('SplitReceipt.json' if not a.crt else f'CRT{a.crt}Receipt.json')
        assert r==json.loads(Path(__file__).with_name(fn).read_bytes())
    print(json.dumps(r,sort_keys=True))
