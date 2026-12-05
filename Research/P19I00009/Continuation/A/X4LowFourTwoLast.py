"""Close x4 Q4 U2 V4 via exhaustive mandatory W exact price roles."""
import json,sys,argparse
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourSquare import U,V,BANK,FIXED,N,F,T,A,L,G,Q,problem,registry,small_rows,sigma
from BigPrime import PrimeRegistry
W=max(BANK[2][4]);F2=(3,41955662893337953,30456670463483758400543898317014660159327)

def run():
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X4LowFourEightReceipt.json').read_bytes());assert 2 in p0['branches']['4']['remaining']
    bk={str(z[0][0]):z for f in ('X4LowFourTwoChains.jsonl','X4LowFourTwoLastChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    old=(A.split,L.cert,G.cert,G.small_rows,G.branch);A.split,L.cert,G.cert,G.small_rows=L.split,ck,ck,small_rows
    try:
        p,_,B,s,c=problem(4);v=V[2]
        for q,e in ((p,6),(Q,4),(U,2),(v,4)):
            _,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        sc=p0['scope']+[Q,4,U,2,v,4];assert sc==[2,6,2,719850697,4,p,6,Q,4,U,2,v,4] and c.d%W==0 and sigma(v,4)==prod(BANK[2][4]);b=set(FIXED[4])|{Q,U,v,W}|set(N[4])|set(F[4,2])|set(BANK[2][4])|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0));assert W in n and all(ck(q) for q in n)
        # The extra absences are proved at the Q4/U2 parent, before V4 is fixed.
        _,_,_,s0,c0=problem(4)
        for q,e in ((p,6),(Q,4),(U,2)):
            _,s0,c0=next(z for z in L.split(B,s0,c0,q) if z[0]==e)
        nn=tuple(sorted(q for q in b if c0.d%q==0));ban={5,7};j=A.classes(B,s0,c0,nn,ban);ban|={q for q in (11,17,23,29,31) if q not in nn and q not in dict(s0.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,J in j.values() for e in J[W]});out=[]
        for e,t,a in L.split(B,s,c,W):
            if e not in live:continue
            f=F2 if e==2 else ();assert sigma(W,e)%prod(f)==0 and all(ck(q) for q in f)
            if e==2:assert sigma(W,e)==prod(f)
            b1=b|set(f);s1=sc+[W,e];G.branch=lambda *_:(s1,B,t,a,b1,ban);z=G.run(0,0);out.append(dict(z,height=e));print(e,z,flush=True,file=sys.stderr)
    finally:A.split,L.cert,G.cert,G.small_rows,G.branch=old
    assert [r['height'] for r in out]==live;rem=[r['height'] for r in out if not r['closed']]
    return dict(scope=sc,owner=W,live=live,remaining=rem,results=out,closed=not rem,new_original_exclusions=[])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4LowFourTwoLastReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
