"""Exact second owner spectra on the anchor22/x6 low owner children."""
import argparse
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from A22Low import data,H,V,registry,sigma,split,T,admissible_ratio,small_rows,screen_fresh
from D2 import geometry
from Carrier import scan

OWNER={2:69420709,4:136950327235994577062971}
HINTS={2:{2:(3,38593,41624430229),4:(491,47301476087478084066826260391),
          6:(7,29,43,153610195492689331401814753981,33923,2460681973),
          8:(3,3,433,38593,41624430229,86163854365597272325970894320362843273689629),
          10:(23,365987005099,2248004139679)},
       4:{2:(3,43,4311739357,72612110997747913,464381463025308817)}}
THIRD={2:41624430229,4:47301476087478084066826260391}
THINTS={2:{2:(3,7,82504437710976829651),4:(3011,2844370271,350506697389538932924186441361),
           6:(127,703753,2706620244055577412053,8906747817592283,2413900410821664619),
           10:(51200381,23613681371831),12:(677,859,8153322347)},
        4:{2:(3,2767,739509695950591,364481173466842910323152097060210141603)}}


def source(p,third):
    _,B,st,a,named,_=data(6,p)
    root=[2,6,22,47,6,256128979,p]
    if third is None:return B,st,a,named,OWNER[p],root
    assert p==2 and third in THIRD
    e,st,a=next(v for v in split(B,st,a,OWNER[p]) if v[0]==third); assert e==third
    named,_=child(p,e,st,a,named)
    return B,st,a,named,THIRD[third],root+[OWNER[p],e]


def child(p,n,st,a,named,refine=False,third=None):
    target=OWNER[p] if third is None else THIRD[third]
    table=HINTS[p] if third is None else THINTS[third]
    hs=table.get(n,()); assert sigma(target,n)%prod(hs)==0
    if n==2 or (third is None and p==2 and n in (4,6,8)):assert sigma(target,n)==prod(hs)
    reg=registry();assert all(reg(r) for r in hs)
    pool=named.keys()|set(hs)|set(T.O.primes(3000))
    named={q:T.R.C.valuation(a.d,q) for q in pool if a.d%q==0}
    U=a.d//prod(q**c for q,c in named.items());blocks=[]
    for q,e in st.exact:
        if refine and q==target and e==8:
            choices=((3,sigma(q,2)),(9,q**6+q**3+1))
        else:choices=((e+1,sigma(q,e)),)
        for d,z in choices:
            Z=gcd(z,U)
            if Z>1:blocks.append((d,Z))
    assert prod(Z for _,Z in blocks)==U and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return named,blocks


def run(p,selected,third=None):
    B,st,a,named,owner,scope=source(p,third);spectrum=[];out={}
    for e,ch,c in split(B,st,a,owner):
        spectrum.append(e)
        if selected and e not in selected:continue
        if c.sigma%27==0 and c.d%7==0:
            from BanCost import theorem
            assert theorem()
            out[str(e)]=dict(closed=True,local_banned_owner=7,output_v3=T.R.C.valuation(c.sigma,3))
            continue
        try:n,blocks=child(p,e,ch,c,named,third=third)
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
        else:z=dict(closed=min(r[:2])>B,floors=[len(str(int(t)))-1 for t in r[:2]])
        out[str(e)]=z;print(e,z,flush=True,file=sys.stderr)
    return dict(scope=scope,owner=owner,live=spectrum,results=out,
                open=[h for h in spectrum if not out.get(str(h),{}).get('closed')])


def crt(p,h,class_cap,limit,third=None):
    B,st,a,named,owner,scope=source(p,third)
    e,st,c=next(row for row in split(B,st,a,owner) if row[0]==h);assert e==h
    n,blocks=child(p,h,st,c,named,True,third)
    assert all(gcd(k,Z)==1 and k in (3,5,7,9,11,13,17,19,23) for k,Z in blocks)
    ts=tuple(q for q,e in st.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**e)
    z,bounds=geometry(B,dict(st.exact),c,ts,n,blocks)
    fresh=screen_fresh(ts,dict(st.exact),c.d,bounds[0],z['fresh_order_pairs']) if z['counts']['ordinary_placement'][0] else None
    bad_fresh=bool(fresh and any(fresh[k] for k in ('unresolved','match','guard')))
    ready=not (z['interior'] or z['counts']['named_placement'] or bad_fresh);scans=[]
    if ready:
        for j,(k,Z) in enumerate(blocks):
            scans.append(scan(ts,k,Z,bounds[j+1],z['merged'][j],1_000_001,limit,class_cap,
                              z['geometry_order_pairs'][j],False,True))
    return dict(scope=scope+[owner,h],geometry_counts=z['counts'],fresh=fresh,ready=ready,scans=scans,
                closed=ready and all(not (t['guarded'] or t['oversize'] or t['divisors']) for t in scans))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('parent',type=int,choices=tuple(OWNER));p.add_argument('height',type=int,nargs='*')
    p.add_argument('--third',type=int,choices=tuple(THIRD))
    p.add_argument('--crt',type=int);p.add_argument('--classes',type=int);p.add_argument('--limit',type=int,default=128)
    p.add_argument('--check',action='store_true')
    a=p.parse_args(); expect=1
    classes=expect if a.classes is None else a.classes
    assert 1<=classes<=12_000_000 and 1<=a.limit<=2048
    r=crt(a.parent,a.crt,classes,a.limit,a.third) if a.crt else run(a.parent,a.height,a.third)
    if a.check:
        assert not a.height and (classes,a.limit)==(expect,128)
        stem=f'Anchor22X6Child{a.parent}' if a.third is None else f'Anchor22X6Child{a.parent}Third{a.third}'
        fn=stem+('SplitReceipt.json' if not a.crt else f'CRT{a.crt}Receipt.json')
        assert r==json.loads(Path(__file__).with_name(fn).read_bytes())
    print(json.dumps(r,sort_keys=True))
