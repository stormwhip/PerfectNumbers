"""Exact x10 owner split and low-CRT projection for anchor 22."""
import argparse
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import H,V,local_seed,registry,replay_bans,seed,sigma,split
from TerminalPrice import T,admissible_ratio
from D2 import projection,geometry
from Carrier import scan
from PriceSpeed import small_rows

OWNER=398959160491
FACTORS=(134707,OWNER)
SQUARE=(3,37,1433949655316058148843)
HINTS={2:SQUARE,4:(5,521),6:(449,),8:(3,37,271),10:(11,23,463),12:(79,11467)}


def problem():
    assert __debug__ and replay_bans()['whole_h6_forbids']==5
    reg=registry();s=local_seed(seed(22,10));B,st=V._seed(s,reg);a=V._arithmetic(st)
    assert a.d%OWNER==0 and prod(FACTORS)==sigma(47,10) and all(reg(r) for r in FACTORS)
    assert [22,47,10] in json.loads((H/'Coverage.json').read_bytes())['h6_triples_remaining']
    return s,B,st,a


def data(h):
    s,B,st,a=problem()
    e,st,a=next(row for row in split(B,st,a,OWNER) if row[0]==h);assert e==h
    reg=registry(); hs=HINTS.get(h,()); assert sigma(OWNER,h)%prod(hs)==0 and all(reg(p) for p in hs)
    if h==2:assert sigma(OWNER,h)==prod(SQUARE)
    cand=set(FACTORS)|set(hs)|set(T.O.primes(3000))
    named={p:T.R.C.valuation(a.d,p) for p in cand if a.d%p==0}
    assert all(reg(p) for p in named)
    U=a.d//prod(p**c for p,c in named.items()); blocks=[]
    for p,e in st.exact:
        Z=gcd(sigma(p,e),U)
        if Z>1:blocks.append((e+1,Z))
    assert prod(Z for _,Z in blocks)==U and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return s+f'exact {OWNER} {h}\n',B,st,a,named,blocks


def geom(h):
    s,B,st,c,named,raw_blocks=data(h)
    U=c.d//prod(p**v for p,v in named.items()); blocks=[]
    for p,e in st.exact:
        if p==OWNER and e==8:
            choices=((3,sigma(p,2)),(9,p**6+p**3+1))
        else:choices=((e+1,sigma(p,e)),)
        for k,Z in choices:
            Z=gcd(U,Z)
            if Z>1:blocks.append((k,Z))
    assert prod(Z for _,Z in blocks)==U and all(gcd(Z,k)==1 for k,Z in blocks)
    assert all(k in (3,7,9,23) for k,_ in blocks)
    assert all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return s,B,st,c,named,blocks


def crt(h,class_cap=2_000_000,limit=64,detail=False,two_sided=False):
    s,B,st,c,named,blocks=geom(h)
    ts=tuple(p for p,e in st.exact if p>(B//c.x).bit_length()+1 and c.sigma%p**e)
    z,bounds=geometry(B,dict(st.exact),c,ts,named,blocks)
    ready=not (z['interior'] or z['counts']['named_placement'] or z['counts']['ordinary_placement'][0]); scans=[]
    if ready:
        for j,(k,Z) in enumerate(blocks):
            scans.append(scan(ts,k,Z,bounds[j+1],z['merged'][j],1_000_001,limit,class_cap,
                              z['geometry_order_pairs'][j],detail,two_sided))
    return dict(scope=[2,6,22,47,10,OWNER,h],geometry_counts=z['counts'],ready=ready,
                scans=scans,closed=ready and all(not (r['guarded'] or r['oversize'] or r['divisors']) for r in scans))


def run(selected):
    _,B,st,a=problem()
    spectrum=[]; out={}
    for e,_,_ in split(B,st,a,OWNER):
        spectrum.append(e)
        if selected and e not in selected:continue
        _,_,ch,c,named,blocks=data(e)
        rows=dict(ch.exact)
        ts=tuple(p for p,h in ch.exact if p>(B//c.x).bit_length()+1 and c.sigma%p**h)
        cap=B//(c.x*(c.d//max(Z for _,Z in blocks)))
        def net(p,e,ts,gs,rows,out):
            if p not in named:
                v=T.R.C.valuation(c.d,p)
                if e<v or c.x*(c.d//p**v)*p**e>B:return None
            return admissible_ratio(p,e,ts,gs,rows,out)
        old,reg,small,high=T.ratio,T.O.owner_registry,T.small_rows,T.high
        T.ratio,T.O.owner_registry=net,registry
        T.small_rows=lambda ts,gs,e,C:small_rows(T,ts,gs,e,min(cap,C))
        T.high=lambda p,g,C,d,eu:high(p,g,min(cap,C),d,eu)
        try:r=T.cost(rows,ts,hints=tuple(named))
        finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,small,high
        z={'closed':False} if r is None else dict(closed=min(r[:2])>B,floors=[len(str(int(q)))-1 for q in r[:2]])
        out[str(e)]=z; print(e,z,flush=True,file=sys.stderr)
    return dict(scope=[2,6,22,47,10],owner=OWNER,live=spectrum,results=out,
                open=[h for h in spectrum if not out.get(str(h),{}).get('closed')])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,nargs='*');p.add_argument('--square',action='store_true')
    p.add_argument('--crt',type=int,choices=(2,6,8));p.add_argument('--check',action='store_true')
    p.add_argument('--classes',type=int); p.add_argument('--per-class',type=int);p.add_argument('--detail',action='store_true')
    a=p.parse_args(); expect={2:(12_000_000,512),6:(12_000_000,64)}.get(a.crt,(2_000_000,64))
    classes,limit=(a.classes or expect[0],a.per_class or expect[1])
    assert 1<=classes<=12_000_000 and 1<=limit<=2048
    if a.check:assert (classes,limit)==expect
    if a.square:
        z=projection(geom(2),[2,6,22,47,10,OWNER,2]);z.pop('interior');z.pop('exterior')
    elif a.crt:z=crt(a.crt,classes,limit,a.detail,two_sided=a.crt==2)
    else:z=run(a.height)
    if a.check:
        assert not a.height
        name='Anchor22X10SquareReceipt.json' if a.square else f'Anchor22X10CRT{a.crt}Receipt.json' if a.crt else 'Anchor22X10SplitReceipt.json'
        assert z==json.loads(Path(__file__).with_name(name).read_bytes())
    print(json.dumps(z,sort_keys=True))
