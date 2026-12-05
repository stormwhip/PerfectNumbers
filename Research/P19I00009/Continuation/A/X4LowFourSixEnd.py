"""Q4 U6 V2 W2 compulsory K: final narrow exact partition."""
import json,sys,argparse
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourSixLast import U,V,W,K,FS,Q,FIXED,N,F,T,A,L,G,problem,registry,small_rows,sigma
from X4LowOwner import D,blocks,discount_gate,geometry,scan
from BigPrime import PrimeRegistry
KF={2:(3,114679,211291,806173261,50370932124859,60952674003865771,3273450970461483115839476018714401800703546079382091),4:(11,71)}

def run(crt):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X4LowFourSixLastReceipt.json').read_bytes());assert p0['remaining']==[2]
    bk={str(z[0][0]):z for f in ('X4LowFourSixChains.jsonl','X4LowFourSixLastChains.jsonl','X4LowFourSixEndChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    old=(A.split,L.cert,G.cert,G.small_rows,G.branch,D.registry,D.small_rows);A.split,L.cert,G.cert,G.small_rows,D.registry,D.small_rows=L.split,ck,ck,small_rows,lambda:ck,small_rows
    try:
        p,_,B,s,c=problem(4);v=V[6]
        for q,e in ((p,6),(Q,4),(U,6),(v,2),(W,2)):
            _,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        sc=p0['scope']+[W,2];assert sc==[2,6,2,719850697,4,p,6,Q,4,U,6,v,2,W,2] and c.d%K==0 and sigma(W,2)==prod(FS[2]);b=set(FIXED[4])|{Q,U,v,W}|set(N[4])|set(F[4,6])|set(FS[2])|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0));assert K in n and all(ck(q) for q in n);ban={5,7};j=A.classes(B,s,c,n,ban);live=sorted({e for _,J in j.values() for e in J[K]});assert live==[2,4];out=[]
        for e,t,a in L.split(B,s,c,K):
            if e not in live:continue
            f=KF[e];assert sigma(K,e)%prod(f)==0 and all(ck(q) for q in f)
            if e==2:assert sigma(K,e)==prod(f)
            bb=b|set(f);s1=sc+[K,e];G.branch=lambda *_:(s1,B,t,a,bb,ban);z=G.run(0,0)
            if crt and not z['closed'] and z.get('floors',[0])[0]>2400:
                n1={q:T.R.C.valuation(a.d,q) for q in bb if a.d%q==0};bl=blocks(t,a,n1)
                if bl:
                    rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);g=discount_gate(B,rows,a,n1);v,W1=geometry(B,rows,a,ts,n1,bl,lambda q,k:g(q,k) and q not in ban and all(sigma(q,k)%p for p in ban));u=v['counts'];ok=not(v['interior'] or u['named_placement'] or u['ordinary_placement'][0]);cs=[]
                    if ok:
                        for i,(k,Z) in enumerate(bl):
                            if v['merged'][i]:cs.append(scan(ts,k,Z,W1[i+1],v['merged'][i],1000001,128,1000000000000,v['geometry_order_pairs'][i],False,True,True))
                        assert bool(cs)==bool(any(u['ordinary_placement'][1:]))
                    z.update(closed=ok and all(not(x['guarded'] or x['oversize'] or x['divisors']) for x in cs),geometry=u,carrier=cs)
            out.append(dict(z,height=e));print(e,z,flush=True,file=sys.stderr)
    finally:A.split,L.cert,G.cert,G.small_rows,G.branch,D.registry,D.small_rows=old
    assert [x['height'] for x in out]==live
    rem=[x['height'] for x in out if not x['closed']];return dict(scope=sc,owner=K,live=live,remaining=rem,results=out,closed=not rem,new_original_exclusions=[])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--crt',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.crt)
    if a.check:assert z==json.loads(Path(__file__).with_name('X4LowFourSixEndReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
