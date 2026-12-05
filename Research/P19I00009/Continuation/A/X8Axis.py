"""Anchor2/x8 local exact owner controls after compulsory Euler height one."""
import argparse,json
from pathlib import Path
from math import gcd,prod
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import problem,registry,split,T,admissible_ratio,small_rows,FIXED,OUTPUT,sigma

P,Q=802916437042261,151652506439106063280719133
H={P:{2:(3,13,109,Q),6:(59333,168281)},Q:{}}


def consume(B,st,a,p,e,n):
    _,st,a=next(s for s in split(B,st,a,p) if s[0]==e)
    f=H[p].get(e,());assert sigma(p,e)%prod(f)==0 and all(registry()(q) for q in f)
    if (p,e)==(P,2):assert sigma(p,e)==prod(f)
    return st,a,n|set(f)


def run(level):
    p,s,B,st,a=problem(8);scope=[2,6,2,719850697,8,p,1]
    _,st,a=next(z for z in split(B,st,a,p) if z[0]==1)
    assert st.euler and [(q,e) for q,e in st.exact if e%2]==[(p,1)]
    nom=set(FIXED[8])|set(OUTPUT[8][1])|set(T.O.primes(3000));p=P
    if level==2:
        st,a,nom=consume(B,st,a,P,2,nom);scope.extend((P,2));p=Q
    assert registry()(p) and a.d%p==0
    live=[];res={}
    for e,ch,c in split(B,st,a,p):
        live.append(e);_,_,n=consume(B,st,a,p,e,nom)
        n={q for q in n if c.d%q==0};assert all(registry()(q) for q in n)
        D=c.d//prod(q**T.R.C.valuation(c.d,q) for q in n)
        blocks=[gcd(D,sigma(r,k)) for r,k in ch.exact]
        cap=B//(c.x*(c.d//max(blocks))) if prod(blocks)==D and all(gcd(Z,W)==1 for i,Z in enumerate(blocks) for W in blocks[i+1:]) else B//c.x
        rows=dict(ch.exact); ts=tuple(q for q,k in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k)
        old,reg,sm,hi=T.ratio,T.O.owner_registry,T.small_rows,T.high
        T.ratio,T.O.owner_registry=admissible_ratio,registry
        T.small_rows=lambda ts,gs,k,C:small_rows(T,ts,gs,k,min(C,cap))
        T.high=lambda q,g,C,d,eu:hi(q,g,min(C,cap),d,eu)
        try:r=T.cost(rows,ts,hints=tuple(n))
        finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,sm,hi
        if r is None: z=dict(closed=True,no_ordinary_owner=True)
        else:z=dict(closed=r[0]>B,floor=len(str(int(r[0])))-1)
        res[str(e)]=z;print(e,z,file=sys.stderr,flush=True)
    return dict(scope=scope,owner=p,live=live,open=[e for e in live if not res[str(e)]['closed']],results=res)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('level',type=int,choices=(1,2));p.add_argument('--check',action='store_true');a=p.parse_args()
    r=run(a.level)
    if a.check:assert r==json.loads(Path(__file__).with_name(f'X8EulerLevel{a.level}Receipt.json').read_bytes())
    print(json.dumps(r,sort_keys=True))
