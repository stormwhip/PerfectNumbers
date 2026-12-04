"""Exhaust the x4 Q4/U1 fixed Euler using exact V and W support partitions."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowOwner import N,Q,A,FIXED,T,problem,split,sigma,registry,small_rows,X,L,price,lower
from BigPrime import PrimeRegistry

U=max(N[4]);V=32838208057;W=61932449307957883861
F={4:(57371641,327267043090601,W),6:(71,17661124505094727729919519627685446340510723794104006835928617),10:(23,4049),12:(26573,)}


def run():
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X4SexticThreeReceipt.json').read_bytes());assert 4 in p0['sextic_remaining']
    bk={str(z[0][0]):z for ln in (d/'X4LowFourEulerChains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list) and z[0][0] in (W,F[6][1])};R=PrimeRegistry(bk);assert all(R(n) for n in (W,F[6][1]));r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);_,s,c=next(z for z in split(B,s,c,p) if z[0]==6);_,s,c=next(z for z in split(B,s,c,Q) if z[0]==4);_,s,c=next(z for z in split(B,s,c,U) if z[0]==1);sc=p0['scope']+[Q,4,U,1]
    assert sc==[2,6,2,719850697,4,p,6,Q,4,U,1] and s.euler and ck(V) and c.d%V==0 and sigma(U,1)==2*6376873*V
    b=set(FIXED[4])|{Q,U,6376873,V}|set(T.O.primes(3000))|set(N[4]);ban={5,7}
    old=(X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split);X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),ck,L.split
    def live(t,a,bank,q):
        n=tuple(sorted(r for r in bank if a.d%r==0));assert q in n and all(ck(r) for r in n);m=A.classes(B,t,a,n,ban);return sorted({h for _,J in m.values() for h in J[q]})
    try:
        h0=live(s,c,b,V);out=[]
        for e,t,a in L.split(B,s,c,V):
            if e not in h0:continue
            f=F.get(e,());assert sigma(V,e)%prod(f)==0 and all(ck(q) for q in f)
            if e in (4,6):assert sigma(V,e)==prod(f)
            bb=b|set(f);sc1=sc+[V,e]
            if e==4:
                h1=live(t,a,bb,W);part=[]
                for h,t1,a1 in L.split(B,t,a,W):
                    if h not in h1:continue
                    z=price(B,t1,a1,bb);part.append(dict(z,scope=sc1+[W,h],height=h));print(e,h,z,flush=True,file=sys.stderr)
                assert [z['height'] for z in part]==h1
                v=dict(closed=all(z['closed'] for z in part),owner=W,live=h1,results=part)
            else:v=price(B,t,a,bb)
            out.append(dict(v,scope=sc1,height=e));print(e,v['closed'],flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,L.cert,A.split=old
    assert [r['height'] for r in out]==h0
    return dict(scope=sc,owner=V,live=h0,results=out,remaining=[r['height'] for r in out if not r['closed']],closed=all(r['closed'] for r in out),new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4LowFourEulerReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
