"""Close x4 Q25439 h30 via the 120-digit compulsory ECPP owner h1/h2."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4SexticMid import N,Q,FIXED,T,A,G,L,problem,split,sigma,registry,small_rows
from X8SquareAxis import price
import X8SquareAxis as X
from GroupedFast import lower
from BigPrime import PrimeRegistry

U=max(N[30])


def run():
    d=Path(__file__).resolve().parent;r=json.loads((d/'X4SexticTenReceipt.json').read_bytes());assert 30 in r['sextic_remaining'] and r['sextic_owner']==Q
    bnk={str(z[0][0]):z for l in (d/'X4SexticMidChains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(l)),list) and z[0][0]==U};R=PrimeRegistry(bnk);assert R(U)
    base=registry()
    def ck(q):return R(q) if q==U else base(q)
    p,_,B,s,a=problem(4);_,s,c=next(v for v in split(B,s,a,p) if v[0]==6);_,s,c=next(v for v in split(B,s,c,Q) if v[0]==30)
    sc=[2,6,2,719850697,4,p,6,Q,30];assert sc==r['scope']+[r['sextic_owner'],30] and sigma(Q,30)==prod(N[30]) and all(ck(q) for q in N[30]) and c.d%U==0
    b=set(FIXED[4])|{Q,U}|set(T.O.primes(3000))|set(N[30]);old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch)
    X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split,ck,small_rows
    try:
        rows=list(L.split(B,s,c,U));active=[];out=[]
        for e,t,a in rows:
            banned=tuple(q for q in (5,7) if a.sigma%q==0)
            if banned:out.append(dict(closed=True,reason='banned fixed output',banned=list(banned),scope=sc+[U,e],height=e));continue
            active.append(e);assert e in (1,2)
            f=(41491,) if e==1 else (3,1399);assert sigma(U,e)%prod(f)==0 and all(ck(q) for q in f);bank=b|set(f)
            if e==1:z=price(B,t,a,bank)
            else:
                G.branch=lambda *_:(sc+[U,e],B,t,a,bank,{5,7});z=G.run(0,0);assert z['scope']==sc+[U,e]
            out.append(dict(z,scope=sc+[U,e],height=e))
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split,G.cert,G.small_rows,G.branch=old
    assert active==[1,2] and all(t['closed'] for t in out)
    return dict(scope=sc,owner=U,live=[e for e,_,_ in rows],active=active,results=out,closed=True,new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');v=p.parse_args();z=run()
    if v.check:assert z==json.loads(Path(__file__).with_name('X4SexticThirtyReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
