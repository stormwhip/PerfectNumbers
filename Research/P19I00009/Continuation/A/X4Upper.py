"""Additional scoped paid proof for anchor2/x4; never credits a whole triple."""
import argparse,json
from math import gcd,prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import problem,split,registry,sigma,T,FIXED
from D2 import geometry
from X24Deep import discount_gate
from Carrier import scan

HINTS={10:(199,106921,19273607,58537777,7303596499),12:(157,3470611,1960829209)}
CAP={10:1,12:7_500_000}


def run(e,cap):
    p,_,B,st,a=problem(4)
    _,st,c=next(z for z in split(B,st,a,p) if z[0]==e); assert not st.euler
    f=HINTS[e];assert sigma(p,e)%prod(f)==0 and all(registry()(q) for q in f)
    ns=set(FIXED[4])|set(f)|set(T.O.primes(3000))
    named={q:T.R.C.valuation(c.d,q) for q in ns if c.d%q==0};D=c.d//prod(q**v for q,v in named.items())
    b=[(k+1,gcd(D,sigma(q,k))) for q,k in st.exact if gcd(D,sigma(q,k))>1]
    assert prod(Z for _,Z in b)==D and all(k in (7,11,13) and gcd(k,Z)==1 for k,Z in b)
    assert all(gcd(Z,W)==1 for i,(_,Z) in enumerate(b) for _,W in b[i+1:])
    rows=dict(st.exact);ts=tuple(q for q,k in st.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**k)
    z,U=geometry(B,rows,c,ts,named,b,discount_gate(B,rows,c,named))
    ready=not(z['interior'] or z['counts']['named_placement'] or z['counts']['ordinary_placement'][0]);ss=[]
    if ready:
        ss=[scan(ts,k,Z,U[i+1],z['merged'][i],1_000_001,128,cap,z['geometry_order_pairs'][i],False,True,True) for i,(k,Z) in enumerate(b)]
    return dict(scope=[2,6,2,719850697,4,p,e],geometry_counts=z['counts'],ready=ready,scans=ss,
                closed=ready and all(not(v['guarded'] or v['oversize'] or v['divisors']) for v in ss))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=tuple(CAP))
    p.add_argument('--classes',type=int);p.add_argument('--check',action='store_true');a=p.parse_args()
    cap=CAP[a.e] if a.classes is None else a.classes;assert 1<=cap<=40_000_000
    r=run(a.e,cap)
    if a.check:
        assert cap==CAP[a.e]
        assert r==json.loads(Path(__file__).with_name(f'X4Upper{a.e}Receipt.json').read_bytes())
    print(json.dumps(r,sort_keys=True))
