"""Close or refine Q4 U6 V2's mandatory W using exact ECPP-supported prices."""
import json,sys,argparse
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourSquare import U,V,FILE,BANK,problem,split,Q,FIXED,N,F,T,A,L,G,X,registry,small_rows,lower,price,sigma
from BigPrime import PrimeRegistry
W=BANK[6][2][0];K=767443771089930775218681084936184858141670079642703;J=5427454617021777491929523278129
FS={1:(2,11,443,J),2:(3,13,93483301752829819,K),4:(41,41),6:(29,701,5783,7253),8:(3,3,13,93483301752829819,K),9:(2,11,41,41,131,443,J),10:()}

def run(sel):
    d=Path(__file__).resolve().parent;a0=json.loads((d/'X4LowFourEightReceipt.json').read_bytes());assert 6 in a0['branches']['4']['remaining']
    bk={str(z[0][0]):z for file in ('X4LowFourSixChains.jsonl','X4LowFourSixLastChains.jsonl') for ln in (d/file).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);v=V[6]
    for q,e in ((p,6),(Q,4),(U,6),(v,2)):
        _,s,c=next(z for z in split(B,s,c,q) if z[0]==e)
    sc=a0['scope']+[Q,4,U,6,v,2];assert sc==[2,6,2,719850697,4,p,6,Q,4,U,6,v,2] and c.d%W==0 and ck(W) and sigma(v,2)==W
    b=set(FIXED[4])|{Q,U,v,W}|set(N[4])|set(F[4,6])|set(T.O.primes(3000));ban={5,7};n=tuple(sorted(q for q in b if c.d%q==0));assert all(ck(q) for q in n)
    o=(X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,G.branch);X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),L.split,ck,ck,small_rows
    try:
        j=A.classes(B,s,c,n,ban);ban|={q for q in (11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,JJ in j.values() for e in JJ[W]});sel=sel or live;assert set(sel)<=set(live);out=[]
        for e,t,a in L.split(B,s,c,W):
            if e not in sel:continue
            f=FS[e];assert sigma(W,e)%prod(f)==0 and all(ck(q) for q in f)
            if e in (1,2):assert sigma(W,e)==prod(f)
            bb=b|set(f);s1=sc+[W,e];pre=sorted(q for q in ban if a.sigma%q==0)
            if pre:z=dict(closed=True,banned_output=pre)
            elif e%2:z=price(B,t,a,bb)
            else:G.branch=lambda *_:(s1,B,t,a,bb,ban);z=G.run(0,0)
            out.append(dict(z,scope=s1,height=e));print(e,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert,G.cert,G.small_rows,G.branch=o
    assert [x['height'] for x in out]==sel;rem=[e for e in live if not any(x['height']==e and x['closed'] for x in out)]
    return dict(scope=sc,owner=W,live=live,remaining=rem,results=out,closed=not rem,new_original_exclusions=[])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('sel',type=int,nargs='*');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.sel)
    if a.check:assert not a.sel and z==json.loads(Path(__file__).with_name('X4LowFourSixLastReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
