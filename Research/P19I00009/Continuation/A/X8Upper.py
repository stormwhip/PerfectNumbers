"""Strict fixed-Euler proof for two deeper anchor-2/x8 owner heights."""
import argparse,json
from pathlib import Path
from math import gcd,prod
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8Axis import P,Q,problem,registry,split,T,admissible_ratio,small_rows,FIXED,OUTPUT,sigma
from X24Deep import discount_gate

OWNER=43182706001
HINTS={2:(3,13,109,Q),6:(59333,168281),8:(3,3,13,37,109,Q,1297,405001,156210836473),
       10:(23,67,947,1286209),12:()}
SQUARE=(31,373,6145081,26243488801)


def run(h):
    r,_,B,st,a=problem(8)
    _,st,a=next(z for z in split(B,st,a,r) if z[0]==1)
    assert st.euler and [(q,k) for q,k in st.exact if k%2]==[(r,1)]
    _,st,a=next(z for z in split(B,st,a,P) if z[0]==h)
    assert a.d%OWNER==0 and registry()(OWNER)
    hints=HINTS[h]
    assert sigma(P,h)%prod(hints)==0 and sigma(OWNER,2)==prod(SQUARE)
    assert all(registry()(q) for q in hints+SQUARE)
    base=set(FIXED[8])|set(OUTPUT[8][1])|set(T.O.primes(3000))|set(hints)
    live=[];out={}
    for e,ch,c in split(B,st,a,OWNER):
        live.append(e)
        n={q:T.R.C.valuation(c.d,q) for q in base|(set(SQUARE) if e==2 else set()) if c.d%q==0}
        U=c.d//prod(q**v for q,v in n.items()); blocks=[gcd(U,sigma(q,j)) for q,j in ch.exact]
        cap=B//(c.x*(c.d//max(blocks))) if prod(blocks)==U and all(gcd(Z,W)==1 for i,Z in enumerate(blocks) for W in blocks[i+1:]) else B//c.x
        rows=dict(ch.exact); ts=tuple(q for q,k in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k)
        old,reg,sm,hi=T.ratio,T.O.owner_registry,T.small_rows,T.high
        T.ratio,T.O.owner_registry=admissible_ratio,registry
        gate=discount_gate(B,rows,c,n)
        T.small_rows=lambda ts,gs,k,C:small_rows(T,ts,gs,k,min(C,cap),gate)
        T.high=lambda q,g,C,d,eu:hi(q,g,min(C,cap),d,eu)
        try:v=T.cost(rows,ts,hints=tuple(n))
        finally:T.ratio,T.O.owner_registry,T.small_rows,T.high=old,reg,sm,hi
        assert ch.euler
        out[str(e)]=dict(closed=True,no_ordinary_owner=True) if v is None else dict(closed=v[0]>B,floor=len(str(int(v[0])))-1)
    return dict(scope=[2,6,2,719850697,8,r,1,P,h],owner=OWNER,live=live,results=out,
                open=[e for e in live if not out[str(e)]['closed']])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('h',type=int,choices=tuple(HINTS));p.add_argument('--check',action='store_true');a=p.parse_args()
    z=run(a.h)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X8Upper{a.h}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
