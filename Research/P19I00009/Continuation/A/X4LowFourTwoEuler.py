"""Exact fixed Euler V1 census inside x4 Q4/U2, via compulsory W2987552173."""
import argparse,json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4LowFourSquare import U,V,BANK,N,Q,FIXED,F,T,A,L,X,problem,registry,small_rows,lower,price,sigma
from BigPrime import PrimeRegistry
W=2987552173
P=72999888496724530698246640430004210356861909;S=28862013756208759468134473737802924901501556880775034739605097
FS={4:(491,3596251,3670571,1171321351,10493510871401),6:(3557,2738337211,P),10:(11,463,6029,97879,8878417043,73550279771,S),12:(53,),16:(),18:(),22:(),24:(151,491,3596251,3670571,1171321351,10493510871401),28:(754639,),30:(586769,),34:(421,491,3557,4481,9941,292531,3596251,3670571,1171321351,10493510871401,2738337211,P),36:(23459,368521),40:(83,1231,32309),42:()}

def run(sel):
    d=Path(__file__).resolve().parent;p0=json.loads((d/'X4LowFourOnlyReceipt.json').read_bytes());assert p0['remaining']==[2]
    bk={str(z[0][0]):z for ln in (d/'X4LowFourTwoEulerChains.jsonl').read_bytes().splitlines() if isinstance((z:=json.loads(ln)),list)};R=PrimeRegistry(bk);r=registry()
    def ck(q):return R(q) if str(q) in bk else r(q)
    p,_,B,s,c=problem(4);v=V[2];o=(X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert);X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert=ck,small_rows,L.split,lambda T,r,z,h:lower(T,r,z,h,B),L.split,ck
    try:
        for q,e in ((p,6),(Q,4),(U,2)):
            _,s,c=next(z for z in L.split(B,s,c,q) if z[0]==e)
        b=set(FIXED[4])|{Q,U,v}|set(N[4])|set(F[4,2])|set(T.O.primes(3000));n=tuple(sorted(q for q in b if c.d%q==0));assert all(ck(q) for q in n);ban={5,7};j=A.classes(B,s,c,n,ban);ban|={q for q in (11,17,23,29,31) if q not in n and q not in dict(s.exact) and all(w*A.ratio(q,1 if q%4==1 else 2)>2 for w,_ in j.values())}
        _,s,c=next(z for z in L.split(B,s,c,v) if z[0]==1);b|=set(BANK[2][1]);sc=p0['scope']+[U,2,v,1];assert sc==[2,6,2,719850697,4,p,6,Q,4,U,2,v,1] and c.d%W==0 and sigma(v,1)==prod(BANK[2][1]) and s.euler
        n=tuple(sorted(q for q in b if c.d%q==0));assert all(ck(q) for q in n);j=A.classes(B,s,c,n,ban);live=sorted({e for _,JJ in j.values() for e in JJ[W]});sel=sel or live;assert set(sel)<=set(live);out=[]
        for e,t,a in L.split(B,s,c,W):
            if e not in sel:continue
            f=FS.get(e,());assert sigma(W,e)%prod(f)==0 and all(ck(q) for q in f)
            if e in (4,6,10):assert sigma(W,e)==prod(f)
            z=price(B,t,a,b|set(f));out.append(dict(z,scope=sc+[W,e],height=e));print(e,z,flush=True,file=sys.stderr)
    finally:X.F.certify,X.F.small_rows,X.F.split,X.lower,A.split,L.cert=o
    assert [x['height'] for x in out]==sel;rem=[e for e in live if not any(x['height']==e and x['closed'] for x in out)];return dict(scope=sc,owner=W,live=live,remaining=rem,closed=not rem,results=out,new_original_exclusions=[])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('selected',type=int,nargs='*');p.add_argument('--check',action='store_true');a=p.parse_args();z=run(a.selected)
    if a.check:assert not a.selected and z==json.loads(Path(__file__).with_name('X4LowFourTwoEulerReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
