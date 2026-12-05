"""The last anchor22/x8 split, below exact v_567332587=2."""
import argparse
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from A22Low import data,crt as outer_crt,H,V,registry,sigma,split,T,admissible_ratio,small_rows,screen_fresh
from D2 import geometry
from Carrier import scan

OWNER=30139178647
HINTS={2:(3,7,19,16952251,134295838693),4:(31,213481,124682278071476794164021534734845751),
       6:(659,),8:(3,3,7,19,134295838693,16952251,74364427,2683),10:(1013,)}


def child(e,st,a,named,refine=False):
    hs=HINTS.get(e,()); assert sigma(OWNER,e)%prod(hs)==0
    if e in (2,4):assert sigma(OWNER,e)==prod(hs)
    reg=registry(); assert all(reg(p) for p in hs)
    pool=named.keys()|set(hs)|set(T.O.primes(3000))
    named={p:T.R.C.valuation(a.d,p) for p in pool if a.d%p==0}
    U=a.d//prod(p**c for p,c in named.items());blocks=[]
    for p,e in st.exact:
        if refine and p==OWNER and e==8:
            choices=((3,sigma(p,2)),(9,p**6+p**3+1))
        else: choices=((e+1,sigma(p,e)),)
        for k,z in choices:
            Z=gcd(z,U)
            if Z>1:blocks.append((k,Z))
    assert prod(Z for _,Z in blocks)==U and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return named,blocks


def run(selected):
    _,B,st,a,named,_=data(8,2);spectrum=[];out={}
    for e,ch,c in split(B,st,a,OWNER):
        spectrum.append(e)
        if selected and e not in selected:continue
        if c.sigma%27==0 and c.d%7==0:
            L=T.R.HERE/'LeadCells/H6LocalBans.py'
            import runpy
            ban=runpy.run_path(str(L))['run']()
            # Every fixed exponent at 3 is even since 3 is not Euler.
            assert ban['whole_h6_forbids']==5 and ban['conditional']=='7 excluded when 3^4 | N; if 7 | N then 3^2 || N'
            out[str(e)]=dict(closed=True,local_banned_owner=7,output_v3=T.R.C.valuation(c.sigma,3))
            continue
        try:n,blocks=child(e,ch,c,named)
        except AssertionError:
            out[str(e)]={'closed':False,'status':'decomposition guard'};continue
        rows=dict(ch.exact)
        ts=tuple(q for q,h in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**h)
        cap=B//(c.x*(c.d//max(Z for _,Z in blocks)))
        def net(q,e,ts,gs,rows,out):
            if q not in n:
                v=T.R.C.valuation(c.d,q)
                if e<v or c.x*(c.d//q**v)*q**e>B:return None
            return admissible_ratio(q,e,ts,gs,rows,out)
        old,reg,small,high=T.ratio,T.O.owner_registry,T.small_rows,T.high
        T.ratio,T.O.owner_registry=net,registry
        T.small_rows=lambda ts,gs,e,C:small_rows(T,ts,gs,e,min(cap,C))
        T.high=lambda q,g,C,d,eu:high(q,g,min(cap,C),d,eu)
        try:r=T.cost(rows,ts,hints=tuple(n))
        finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,small,high
        if r is None:
            impossible=sorted(q for q in n if not any(split(B,ch,c,q)))
            z=dict(closed=bool(impossible),impossible_owners=impossible)
        else:z=dict(closed=min(r[:2])>B,floors=[len(str(int(q)))-1 for q in r[:2]])
        out[str(e)]=z;print(e,z,flush=True,file=sys.stderr)
    return dict(scope=[2,6,22,47,8,567332587,2],owner=OWNER,live=spectrum,results=out,
                open=[h for h in spectrum if not out.get(str(h),{}).get('closed')])


def crt(h,class_cap,limit):
    _,B,st,a,named,_=data(8,2)
    e,st,c=next(row for row in split(B,st,a,OWNER) if row[0]==h);assert e==h
    n,blocks=child(h,st,c,named,True)
    assert all(gcd(k,Z)==1 and k in (3,5,7,9,11,13,17,19,23) for k,Z in blocks)
    ts=tuple(p for p,e in st.exact if p>(B//c.x).bit_length()+1 and c.sigma%p**e)
    z,bounds=geometry(B,dict(st.exact),c,ts,n,blocks)
    fresh=screen_fresh(ts,dict(st.exact),c.d,bounds[0],z['fresh_order_pairs']) if z['counts']['ordinary_placement'][0] else None
    bad_fresh=bool(fresh and any(fresh[k] for k in ('unresolved','match','guard')))
    ready=not (z['interior'] or z['counts']['named_placement'] or bad_fresh); scans=[]
    if ready:
        for j,(k,Z) in enumerate(blocks):
            scans.append(scan(ts,k,Z,bounds[j+1],z['merged'][j],1_000_001,limit,class_cap,
                              z['geometry_order_pairs'][j],False,True))
    return dict(scope=[2,6,22,47,8,567332587,2,OWNER,h],geometry_counts=z['counts'],fresh=fresh,ready=ready,scans=scans,
                closed=ready and all(not (r['guarded'] or r['oversize'] or r['divisors']) for r in scans))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,nargs='*')
    p.add_argument('--crt',type=int);p.add_argument('--classes',type=int);p.add_argument('--limit',type=int,default=128)
    p.add_argument('--check',action='store_true')
    a=p.parse_args(); expect=500_000 if a.crt==6 else 1
    classes=expect if a.classes is None else a.classes
    assert 1<=classes<=12_000_000 and 1<=a.limit<=2048
    r=crt(a.crt,classes,a.limit) if a.crt else run(a.height)
    if a.check:
        assert not a.height and (classes,a.limit)==(expect,128)
        fn='Anchor22X8SquareSplitReceipt.json' if not a.crt else f'Anchor22X8SquareCRT{a.crt}Receipt.json'
        assert r==json.loads(Path(__file__).with_name(fn).read_bytes())
    print(json.dumps(r,sort_keys=True))
