"""Exact compulsory 22-digit owner refinement on x30 height8/V2."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30LastAxis import V,F,A,L,G,T,X,D,blocks,geometry,discount_gate,scan,FIXED,OUTPUT,problem,split,sigma,registry,small_rows,lower,price
from BigPrime import PrimeRegistry
W=1296199111499917697857;J=648099555749958848929;K=560044045551058690774011304665380886696769
S=63496167181823564698379329648663637998870862472106800726913090289170644672516064932992037195958460302613953633180400602383079557153594315364911702017275532474672826612799850257526576300083104901266791938681141888432943827222428489945984244878580273194684466321467940963022292542396548479686670633318807109528616389152609099261974570678801
FS={1:(2,J),2:(3,K),4:(11,),5:(2,3,J,K),8:(3,3,19,109,397,63649,K),9:(2,11,J),10:(10781,),12:(53,),14:(3,11,241,4591,K),16:(S,),17:(2,3,3,19,37,109,181,397,34327,63649,J,K)}

def run(sel,crt):
    d=Path(__file__).resolve().parent;r0=json.loads((d/'X30LowerTwoReceipt.json').read_bytes());assert 8 in r0['remaining']
    bk={str(z[0][0]):z for f in ('X30Last8Chains.jsonl','X30EightTwoChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);base=registry()
    def ck(q):return R(q) if str(q) in bk else base(q)
    p,_,B,s,c=problem(30);v=V[8]
    for q,e in ((p,8),(v,2)):
        _,s,c=next(z for z in split(B,s,c,q) if z[0]==e)
    sc=r0['scope']+[p,8,v,2];assert sc==[2,6,2,719850697,30,p,8,v,2] and c.d%W==0 and sigma(v,2)==prod(F[8][2]);b=set(FIXED[30])|{p,v}|set(OUTPUT[30][8])|set(F[8][2])|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0));assert W in n and all(ck(q) for q in n);ban={5,7}
    o=(X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,G.branch,D.registry,D.small_rows);X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,D.registry,D.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),L.split,ck,ck,small_rows,lambda:ck,small_rows
    try:
        j=A.classes(B,s,c,n,ban);ban|={q for q in (11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,J0 in j.values() for e in J0[W]});sel=sel or live;assert set(sel)<=set(live);out=[]
        for e,t,a in L.split(B,s,c,W):
            if e not in sel:continue
            f=FS[e];assert sigma(W,e)%prod(f)==0 and all(ck(q) for q in f)
            if e in (1,2,16):assert sigma(W,e)==prod(f)
            bb=b|set(f);s1=sc+[W,e];pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:z=dict(closed=True,banned_output=pre)
            elif e%2:z=price(B,t,a,bb)
            else:
                G.branch=lambda *_:(s1,B,t,a,bb,ban);z=G.run(0,0)
                if crt and not z['closed'] and z.get('floors',[0])[0]>2400:
                    n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1);v1,W1=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%p for p in ban));u=v1['counts'];ok=not(v1['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                        if ok:
                            for i,(k,Z) in enumerate(bl):
                                if v1['merged'][i]:cs.append(scan(ts,k,Z,W1[i+1],v1['merged'][i],1000001,128,1000000000000,v1['geometry_order_pairs'][i],False,True,True))
                            assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                        z.update(closed=ok and all(not(y['guarded'] or y['oversize'] or y['divisors']) for y in cs),geometry=u,carrier=cs)
            out.append(dict(z,scope=s1,height=e));print(e,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=o
    assert [x['height'] for x in out]==sel;rem=[e for e in live if not any(x['height']==e and x['closed'] for x in out)]
    return dict(scope=sc,owner=W,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sel',type=int,nargs='*');p.add_argument('--crt',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.sel,a.crt)
    if a.check:assert not a.sel and z==json.loads(Path(__file__).with_name('X30EightTwoReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
