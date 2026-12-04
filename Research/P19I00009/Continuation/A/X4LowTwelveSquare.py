"""Pay the exact last h12/U2 local owner heights without broad geometry."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticMid import N,Q,FIXED,T,G,A,L,registry,problem,split,sigma,small_rows
from X4LowOwner import F
from BigPrime import PrimeRegistry
from X4SexticMid import D,geometry,discount_gate,blocks

U=max(N[12]);V=385468160232599234545206706637603771792970698784404753793085477321


def run():
    d=Path(__file__).resolve().parent;parent=json.loads((d/'X4SexticEightReceipt.json').read_bytes());assert 12 in parent['sextic_remaining']
    bnk={str(V):json.loads((d/'X4LowOwner12SquareChain.json').read_bytes())}
    for ln in (d/'X4SexticMidChains.jsonl').read_bytes().splitlines():
        t=json.loads(ln)
        if isinstance(t,list) and t[0][0] in (U,):bnk[str(t[0][0])]=t
    R=PrimeRegistry(bnk);assert R(U) and R(V);base=registry()
    def ck(q):return R(q) if q in (U,V) else base(q)
    p,_,B,s,c=problem(4);_,s,c=next(z for z in split(B,s,c,p) if z[0]==6);_,s,c=next(z for z in split(B,s,c,Q) if z[0]==12)
    sc=[2,6,2,719850697,4,p,6,Q,12];assert sc==parent['scope']+[Q,12] and c.d%U==0 and sigma(Q,12)==prod(N[12]);assert all(ck(q) for q in N[12])
    old=(G.cert,L.cert,A.split,G.branch,G.small_rows,D.registry,D.small_rows)
    G.cert,L.cert,A.split,G.small_rows,D.registry,D.small_rows=ck,ck,L.split,small_rows,lambda:ck,small_rows
    try:
        _,s,c=next(z for z in L.split(B,s,c,U) if z[0]==2);f=F[12,2];assert sigma(U,2)==prod(f) and all(ck(q) for q in f) and c.d%V==0
        b=set(FIXED[4])|{Q,U,V}|set(f)|set(N[12])|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0));ban={5,7}
        j=A.classes(B,s,c,n,ban);live=sorted({h for _,J in j.values() for h in J[V]});sc=sc+[U,2];out=[]
        for h,t,a in L.split(B,s,c,V):
            if h not in live:continue
            extra=(3,2371) if h==2 else ();assert sigma(V,h)%prod(extra)==0 and all(ck(q) for q in extra)
            bank=b|set(extra);G.branch=lambda *_:(sc+[V,h],B,t,a,bank,ban);z=G.run(0,0);assert z['scope']==sc+[V,h]
            if h==2 and not z['closed']:
                n1={q:T.R.C.valuation(a.d,q) for q in bank if a.d%q==0};bl=blocks(t,a,n1);assert bl
                rows=dict(t.exact);ts=tuple(q for q,k in t.exact if q>(B//a.x).bit_length()+1 and a.sigma%q**k);gate=discount_gate(B,rows,a,n1)
                g,_=geometry(B,rows,a,ts,n1,bl,lambda q,k:gate(q,k) and q not in ban and all(sigma(q,k)%v for v in ban));h0=g['counts']
                z.update(geometry=h0,closed=not(g['interior'] or g['exterior'] or h0['named_placement'] or any(h0['ordinary_placement'])))
            out.append(dict(z,height=h));print(h,z,flush=True,file=sys.stderr)
    finally:G.cert,L.cert,A.split,G.branch,G.small_rows,D.registry,D.small_rows=old
    assert [z['height'] for z in out]==live
    return dict(scope=sc,owner=V,live=live,results=out,closed=all(z['closed'] for z in out),new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4LowTwelveSquareReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
