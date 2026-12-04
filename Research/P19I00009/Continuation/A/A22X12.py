"""Bounded exact owner split at anchor22 / 47^12; does not assume closure."""
import argparse
import json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Terminals import H,V,local_seed,registry,replay_bans,seed,sigma,split
from TerminalPrice import T,admissible_ratio
from PriceSpeed import small_rows
from D2 import geometry
from Carrier import scan

OWNER=71265169
FACTORS=(53,2237,14050609,OWNER)
HINTS={2:(3,19,271,328783866373),4:(1247336558509631,2957919361141,6991),
       6:(127,2739409,30412159,12381009896424062089536851067943),
       8:(3,3,19,181,271,63350713,328783866373,3808137135953901775758446609697106549)}
PARTIAL={10:(1453,),12:(13,53),14:(3,19,271,328783866373,19501,6991,2957919361141,3623671,1247336558509631)}


def problem():
    assert __debug__ and replay_bans()['whole_h6_forbids']==5
    reg=registry();s=local_seed(seed(22,12));B,st=V._seed(s,reg);a=V._arithmetic(st)
    assert a.d%OWNER==0 and prod(FACTORS)==sigma(47,12) and all(reg(r) for r in FACTORS)
    assert [22,47,12] in json.loads((H/'Coverage.json').read_bytes())['h6_triples_remaining']
    return s,B,st,a


def data(h,refine=False):
    s,B,st,a=problem();reg=registry()
    e,st,a=next(row for row in split(B,st,a,OWNER) if row[0]==h);assert e==h
    hs=HINTS.get(h,PARTIAL.get(h,())); assert sigma(OWNER,h)%prod(hs)==0 and all(reg(p) for p in hs)
    if h in HINTS:assert sigma(OWNER,h)==prod(hs)
    cand=set(FACTORS)|set(hs)|set(T.O.primes(3000))
    named={p:T.R.C.valuation(a.d,p) for p in cand if a.d%p==0}
    assert all(reg(p) for p in named)
    D=a.d//prod(p**c for p,c in named.items());blocks=[]
    for p,e in st.exact:
        if refine and p==OWNER and e==8:
            choices=((3,sigma(p,2)),(9,p**6+p**3+1))
        elif refine and p==OWNER and e==14:
            x=p**8-p**7+p**5-p**4+p**3-p+1
            choices=((3,sigma(p,2)),(5,sigma(p,4)),(15,x))
            assert prod(z for _,z in choices)==sigma(p,e)
        else: choices=((e+1,sigma(p,e)),)
        for j,z in choices:
            Z=gcd(z,D)
            if Z>1:blocks.append((j,Z))
    assert prod(Z for _,Z in blocks)==D and all(gcd(Z,W)==1 for i,(_,Z) in enumerate(blocks) for _,W in blocks[i+1:])
    return s+f'exact {OWNER} {h}\n',B,st,a,named,blocks


def run(selected):
    _,B,st,a=problem();spectrum=[]; out={}
    for e,_,_ in split(B,st,a,OWNER):
        spectrum.append(e)
        if selected and e not in selected:continue
        try: _,_,ch,c,named,blocks=data(e)
        except AssertionError:
            out[str(e)]={'closed':False,'status':'decomposition guard'};continue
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
        if r is None:
            # Check each compulsory owner independently for any legal
            # affordable valuation, including a possible Euler location.
            # Empty original-valuation spectra are absolute contradictions.
            impossible=[p for p in named if not any(split(B,ch,c,p))]
            z=dict(closed=bool(impossible),impossible_owners=sorted(impossible))
        else:z=dict(closed=min(r[:2])>B,floors=[len(str(int(q)))-1 for q in r[:2]])
        out[str(e)]=z;print(e,z,flush=True,file=sys.stderr)
    return dict(scope=[2,6,22,47,12],owner=OWNER,live=spectrum,results=out,
                open=[h for h in spectrum if not out.get(str(h),{}).get('closed')])


def crt(h,class_cap,limit):
    s,B,st,c,named,blocks=data(h,True)
    assert all(gcd(k,Z)==1 and k in (3,5,7,9,11,13,15,23) for k,Z in blocks)
    ts=tuple(p for p,e in st.exact if p>(B//c.x).bit_length()+1 and c.sigma%p**e)
    z,bounds=geometry(B,dict(st.exact),c,ts,named,blocks)
    ready=not (z['interior'] or z['counts']['named_placement'] or z['counts']['ordinary_placement'][0]); scans=[]
    if ready:
        for j,(k,Z) in enumerate(blocks):
            scans.append(scan(ts,k,Z,bounds[j+1],z['merged'][j],1_000_001,limit,class_cap,
                              z['geometry_order_pairs'][j],False,True))
    return dict(scope=[2,6,22,47,12,OWNER,h],geometry_counts=z['counts'],geometry_available=True,
                ready=ready,scans=scans,closed=ready and all(not (r['guarded'] or r['oversize'] or r['divisors']) for r in scans))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,nargs='*')
    p.add_argument('--crt',type=int);p.add_argument('--classes',type=int);p.add_argument('--limit',type=int,default=128)
    p.add_argument('--check',action='store_true')
    a=p.parse_args();expect=4_000_000 if a.crt in (2,4) else 1
    classes=expect if a.classes is None else a.classes
    assert 1<=classes<=12_000_000 and 1<=a.limit<=2048
    r=crt(a.crt,classes,a.limit) if a.crt else run(a.height)
    if a.check:
        assert not a.height and (classes,a.limit)==(expect,128)
        fn='Anchor22X12SplitReceipt.json' if not a.crt else f'Anchor22X12CRT{a.crt}Receipt.json'
        assert r==json.loads(Path(__file__).with_name(fn).read_bytes())
    print(json.dumps(r,sort_keys=True))
