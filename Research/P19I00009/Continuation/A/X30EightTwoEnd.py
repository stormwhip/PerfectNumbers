"""Close x30 h8/V2/W2 via the exact compulsory K partition [2,4,8]."""
import json,sys,argparse
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X30EightTwo import V,F,W,K,FIXED,OUTPUT,T,A,L,G,problem,registry,small_rows,sigma
from BigPrime import PrimeRegistry
Z=22050390206042670873205080073569005108573616296008617632265937149417551953
FS={2:(3,16141,293749,Z),4:(151,70571,264581),8:(3,3,3169,16141,293749,Z)}
def run():
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X30EightTwoReceipt.json').read_bytes());assert p0['remaining']==[2]
    bk={str(z[0][0]):z for f in ('X30Last8Chains.jsonl','X30EightTwoChains.jsonl','X30FurtherChains.jsonl') for ln in (d/f).read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    old=(A.split,L.cert,G.cert,G.small_rows,G.branch);A.split,L.cert,G.cert,G.small_rows=L.split,ck,ck,small_rows
    try:
        p,_,B,s,c=problem(30);v=V[8]
        for q,e in ((p,8),(v,2),(W,2)):
            _,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        sc=p0['scope']+[W,2];assert sc==[2,6,2,719850697,30,p,8,v,2,W,2] and c.d%K==0 and sigma(W,2)==3*K
        b=set(FIXED[30])|{p,v,W,K}|set(OUTPUT[30][8])|set(F[8][2])|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0));assert K in n and all(ck(q) for q in n);ban={5,7};j=A.classes(B,s,c,n,ban);ban|={q for q in (11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())};j=A.classes(B,s,c,n,ban);live=sorted({e for _,J in j.values() for e in J[K]});assert live==[2,4,8];out=[]
        for e,t,a in L.split(B,s,c,K):
            if e not in live:continue
            f=FS[e];assert sigma(K,e)%prod(f)==0 and all(ck(q) for q in f)
            if e==2:assert sigma(K,e)==prod(f)
            b1=b|set(f);s1=sc+[K,e];G.branch=lambda *_:(s1,B,t,a,b1,ban);z=G.run(0,0);out.append(dict(z,height=e));print(e,z,flush=True,file=sys.stderr)
    finally:A.split,L.cert,G.cert,G.small_rows,G.branch=old
    assert [r['height'] for r in out]==live;rem=[r['height'] for r in out if not r['closed']]
    return dict(scope=sc,owner=K,live=live,remaining=rem,results=out,closed=not rem,new_original_exclusions=[])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X30EightTwoEndReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
