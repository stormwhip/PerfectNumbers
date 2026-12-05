"""Try or certify the x4 Q8/U6 exhaustive V=416578649228... partition."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowOwner import N,Q,FIXED,T,A,L,G,X,D,F,problem,split,sigma,registry,small_rows,lower,price,blocks,geometry,discount_gate,scan
from BigPrime import PrimeRegistry
U=max(N[8]);V=max(F[8,6]);W=(42472118926876888187,329864373114217438933107354636845308007727392101)
FS={1:(2,3,3,31,43,105249877,388390704769,W[0]),2:(13,5827,722341,1517143,1640641,38626725032055751,W[1]),4:(271,541,641),5:(2,3,3,3,13,31,43,199,5827,722341,1517143,1640641,38626725032055751,*W),8:(13,73,5827,722341,1517143,1640641,38626725032055751,W[1]),9:(2,3,3,11,31,43,271,541,641,105249877,388390704769,W[0])}


def run(sel,carriers):
    d=Path(__file__).resolve().parent;z0=json.loads((d/'X4LowFourEightReceipt.json').read_bytes());assert 6 in z0['branches']['8']['remaining']
    bk={str(z[0][0]):z for f in ('X4LowOwner8H6Chains.jsonl','X4LowEightSixChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);_,s,c=next(z for z in split(B,s,c,p) if z[0]==6);_,s,c=next(z for z in split(B,s,c,Q) if z[0]==8);_,s,c=next(z for z in split(B,s,c,U) if z[0]==6);scope=z0['scope']+[Q,8,U,6]
    assert scope==[2,6,2,719850697,4,p,6,Q,8,U,6] and c.d%V==0 and sigma(U,6)==prod(F[8,6]);b=set(FIXED[4])|{Q,U}|set(N[8])|set(F[8,6])|set(T.O.primes(3000));ban={5,7}
    old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,D.registry,D.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split,ck,small_rows,lambda:ck,small_rows
    out=[]
    try:
        n=tuple(sorted(q for q in b if c.d%q==0));assert V in n and all(ck(q) for q in n);j=A.classes(B,s,c,n,ban);ban|={q for q in (11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,J in j.values() for e in J[V]});sel=sel or live;assert set(sel)<=set(live)
        for e,t,a in L.split(B,s,c,V):
            if e not in sel:continue
            f=FS[e];assert sigma(V,e)%prod(f)==0 and all(ck(q) for q in f)
            if e in (1,2):assert sigma(V,e)==prod(f)
            bb=b|set(f);sc=scope+[V,e];pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:z=dict(closed=True,banned_output=pre)
            elif e%2:z=price(B,t,a,bb)
            else:
                G.branch=lambda *_:(sc,B,t,a,bb,ban);z=G.run(0,0)
                if carriers and not z['closed'] and z.get('floors',[0])[0]>2400:
                    n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                    if bl:
                        rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1);v,W1=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%p for p in ban));u=v['counts'];ok=not(v['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                        if ok:
                            for i,(k,Z) in enumerate(bl):
                                if v['merged'][i]:cs.append(scan(ts,k,Z,W1[i+1],v['merged'][i],1000001,128,1000000000000,v['geometry_order_pairs'][i],False,True,True))
                            assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                        z.update(closed=ok and all(not(x['guarded'] or x['oversize'] or x['divisors']) for x in cs),geometry=u,carrier=cs)
            out.append(dict(z,scope=sc,height=e));print(e,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old
    assert [r['height'] for r in out]==sel
    rem=[e for e in live if not any(z['height']==e and z['closed'] for z in out)];return dict(scope=scope,owner=V,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sel',type=int,nargs='*');p.add_argument('--geometry',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.sel,a.geometry)
    if a.check:assert z==json.loads(Path(__file__).with_name('X4LowEightSixReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
