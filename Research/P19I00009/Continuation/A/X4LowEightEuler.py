"""Exhaust the x4 Q8/U1 fixed Euler owner 389190999917."""
import argparse,json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowOwner import N,Q,A,FIXED,T,problem,split,sigma,registry,small_rows,X,L,price,lower
from BigPrime import PrimeRegistry

U=max(N[8]);V=389190999917;W=2085731831845008128880334463673109797878263031
F={2:(541,547,511847970671089441),4:(11,W)}


def run():
    d=Path(__file__).resolve().parent;q0=json.loads((d/'X4SexticFiveReceipt.json').read_bytes());assert 8 in q0['sextic_remaining']
    bnk={str(z[0][0]):z for ln in (d/'X4LowEightChains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list) and z[0][0]==W};R=PrimeRegistry(bnk);assert R(W);base=registry()
    def ck(q):return R(q) if q==W else base(q)
    p,_,B,s,c=problem(4);_,s,c=next(z for z in split(B,s,c,p) if z[0]==6);_,s,c=next(z for z in split(B,s,c,Q) if z[0]==8);_,s,c=next(z for z in split(B,s,c,U) if z[0]==1)
    scope=[2,6,2,719850697,4,p,6,Q,8,U,1];assert scope==q0['scope']+[Q,8,U,1] and s.euler and ck(V) and sigma(U,1)==2*23*V and c.d%V==0
    b=set(FIXED[4])|{Q,U,V,23}|set(T.O.primes(3000))|set(N[8]);n=tuple(sorted(q for q in b if c.d%q==0));ban={5,7};j=A.classes(B,s,c,n,ban)
    ban|={q for q in (17,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({h for _,J in j.values() for h in J[V]})
    old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert);X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck
    try:
        out=[]
        for h,t,a in L.split(B,s,c,V):
            if h not in live:continue
            f=F.get(h,());assert sigma(V,h)%prod(f)==0 and all(ck(q) for q in f)
            if f:assert sigma(V,h)==prod(f)
            banned=sorted(q for q in ban if a.sigma%q==0)
            z=dict(closed=True,banned_output=banned) if banned else price(B,t,a,b|set(f));out.append(dict(z,scope=scope+[V,h],height=h));print(h,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert=old
    assert [r['height'] for r in out]==live
    return dict(scope=scope,owner=V,live=live,results=out,remaining=[r['height'] for r in out if not r['closed']],closed=all(r['closed'] for r in out),new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4LowEightEulerReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
