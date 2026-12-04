"""Exact mandatory-owner census on x30 root h2 V18, V22 and V24."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30CommonFactor import P as CF,PLUS
from X30TwoOwners import A,D,FIXED,G,L,OUTPUT,T,V,X,blocks,discount_gate,geometry,lower,price,problem,registry,scan,sigma,small_rows
from BigPrime import PrimeRegistry
WR={h:max(PLUS[h]) for h in (18,22,24,28)}
FS={18:{2:(7,56629,1773259),4:(821,2801,1893781),6:(1877,101627)},22:{1:(2,5,13,648181),2:(3,),4:(191,1263121)},24:{1:(2,3,3,11,12047703404142817519638535739,9946483059057729271386876573321410406509141)},28:{6:(211,379)}}
FULL={(24,1)}


def run(h,sel,crt):
    d=Path(__file__).resolve().parent;z=json.loads((d/'X30TwoSevenReceipt.json').read_bytes());assert z['owner']==V[2] and h in z['remaining'];sc=z['scope']+[V[2],h];w=WR[h]
    bank={str(c[0][0]):c for ln in (d/'X30CommonFactorChains.jsonl').read_bytes().splitlines() if isinstance((c:=json.loads(ln)),list)};r=PrimeRegistry(bank);o=registry();ck=lambda q:r(q) if str(q) in bank else o(q)
    p,_,B,s,c=problem(30);assert c.d%CF==0 and ck(CF);old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split,ck,small_rows,lambda:ck,small_rows
    try:
        for q,k in ((p,2),(V[2],h)):_,s,c=next(x for x in L.split(B,s,c,q) if x[0]==k)
        assert sc==[2,6,2,719850697,30,p,2,V[2],h] and sigma(V[2],h)==prod(PLUS[h]) and c.d%w==0 and all(ck(q) for q in PLUS[h])
        b=set(FIXED[30])|set(OUTPUT[30][2])|set(T.O.primes(3000))|set(PLUS[h])|{p,V[2],CF};n=tuple(sorted(q for q in b if c.d%q==0));ban={5};j=A.classes(B,s,c,n,ban);ban|={q for q in (7,11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(y*A.ratio(q,1 if q%4==1 else 2)>2 for y,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,JJ in j.values() for e in JJ[w]});sel=sel or live;assert set(sel)<=set(live);print('live',h,w,live,sorted(ban),file=sys.stderr,flush=True);out=[]
        for e,t,a in L.split(B,s,c,w):
            if e not in sel:continue
            f=FS[h].get(e,());assert sigma(w,e)%prod(f)==0 and all(ck(q) for q in f)
            if (h,e) in FULL:assert sigma(w,e)==prod(f)
            bb=b|set(f);scope=sc+[w,e];pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:x=dict(closed=True,banned_output=pre)
            elif e%2:x=price(B,t,a,bb)
            else:
                G.branch=lambda *_:(scope,B,t,a,bb,ban);x=G.run(0,0)
                if crt and not x['closed'] and x.get('floors',[0])[0]>2400:
                    n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1);va,Y=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%v for v in ban));u=va['counts'];ok=not(va['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                        if ok:
                            for i,(k,Z) in enumerate(bl):
                                if va['merged'][i]:cs.append(scan(ts,k,Z,Y[i+1],va['merged'][i],1000001,128,1000000000000,va['geometry_order_pairs'][i],False,True,True))
                            assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                        x.update(closed=ok and all(not(r['guarded'] or r['oversize'] or r['divisors']) for r in cs),geometry=u,carrier=cs)
            out.append(dict(x,scope=scope,height=e));print(h,e,x,file=sys.stderr,flush=True)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old
    assert [r['height'] for r in out]==sel;m=[k for k in live if not any(r['height']==k and r['closed'] for r in out)]
    return dict(scope=sc,owner=w,live=live,remaining=m,closed=not m,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('height',type=int,choices=tuple(WR));p.add_argument('sel',type=int,nargs='*');p.add_argument('--crt',action='store_true');a=p.parse_args();print(json.dumps(run(a.height,a.sel,a.crt),sort_keys=True))
