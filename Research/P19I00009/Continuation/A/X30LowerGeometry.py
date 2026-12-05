"""Exact geometry descendants for anchor 2 x30 / 54251 after the 33→12 price split."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import OUTPUT
from X4LowOwner import FIXED,T,A,L,G,D,problem,split,sigma,registry,small_rows,blocks,geometry,discount_gate,scan
from BigPrime import PrimeRegistry
F={16:(159828138061,2003102307285002644672176633743,17586345460310845234820972491901579),18:(2927,15619,349439507875418861335867,9851844986743284272184139,105288743972679817103927510801),30:(44641,70061,211049)}


def run(e,carriers=True):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X30SplitReceipt.json').read_bytes());assert e in p0['open']
    b0={str(z[0][0]):z for l in (d/'X30LowerChains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(l)),list)};R=PrimeRegistry(b0);r=registry()
    def ck(q):return R(q) if str(q) in b0 else r(q)
    p,_,B,s,c=problem(30);assert p==p0['owner']==54251;e,t,a=next(z for z in split(B,s,c,p) if z[0]==e);sc=p0['scope']+[p,e];assert sc==[2,6,2,719850697,30,p,e]
    fs=F.get(e,());assert sigma(p,e)%prod(fs)==0 and all(ck(q) for q in fs)
    bank=set(FIXED[30])|set(T.O.primes(3000))|set(OUTPUT[30].get(e,()))|set(fs);ban={5};n={q:T.R.C.valuation(a.d,q) for q in bank if a.d%q==0};assert all(ck(q) for q in n)
    o=(A.split,L.cert,G.branch,G.cert,G.small_rows,D.registry,D.small_rows);A.split,L.cert,G.cert,G.small_rows,D.registry,D.small_rows=L.split,ck,ck,small_rows,lambda:ck,small_rows
    try:
        j=A.classes(B,t,a,tuple(sorted(n)),ban);ban|={q for q in (7,11,17,23,29,31) if q not in n and q not in dict(t.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};
        G.branch=lambda *_:(sc,B,t,a,bank,ban);z=G.run(0,0);assert z['scope']==sc
        if not z['closed'] and z.get('floors',[0])[0]>2400 and (bl:=blocks(t,a,n)):
            rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n)
            v,W=geometry(B,rows,a,ts,n,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%p for p in ban));u=v['counts'];ok=not(v['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
            if ok:
                for i,(k,Z) in enumerate(bl):
                    if v['merged'][i]:cs.append(scan(ts,k,Z,W[i+1],v['merged'][i],1000001,128,1000000000000 if carriers else 1,v['geometry_order_pairs'][i],False,True,True))
            z.update(closed=ok and all(not(c['guarded'] or c['oversize'] or c['divisors']) for c in cs),geometry=u,carrier=cs)
    finally:A.split,L.cert,G.branch,G.cert,G.small_rows,D.registry,D.small_rows=o
    return dict(z,bans=sorted(ban),new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int);p.add_argument('--census',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.height,not a.census)
    if a.check:assert not a.census and z==json.loads(Path(__file__).with_name(f'X30LowerGeometry{a.height}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
