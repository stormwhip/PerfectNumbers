"""Offline exact anchor-2/x36 low mandatory owner CRT closures."""
import argparse,json
from pathlib import Path
from math import gcd,prod
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import problem,split,registry,sigma,T,FIXED,OUTPUT
from D2 import geometry
from X24Deep import discount_gate
from Carrier import scan

CAP={2:2_300_000,4:900_000,6:3_600_000,10:2_100_000,16:3_000_000}


def run(e,cap):
    p,s,B,st,a=problem(36)
    _,ch,c=next(z for z in split(B,st,a,p) if z[0]==e)
    assert not ch.euler and all(registry()(q) for q in OUTPUT[36].get(e,()))
    known=set(FIXED[36])|set(OUTPUT[36].get(e,()))|set(T.O.primes(3000))
    named={q:T.R.C.valuation(c.d,q) for q in known if c.d%q==0};D=c.d//prod(q**v for q,v in named.items())
    b=[(f+1,gcd(D,sigma(q,f))) for q,f in ch.exact];b=[z for z in b if z[1]>1]
    assert prod(Z for _,Z in b)==D and all(k in (3,5,7,11,17,37) and gcd(k,Z)==1 for k,Z in b)
    assert all(gcd(Z,W)==1 for i,(_,Z) in enumerate(b) for _,W in b[i+1:])
    rows=dict(ch.exact);ts=tuple(q for q,f in ch.exact if q>(B//c.x).bit_length()+1 and c.sigma%q**f)
    z,U=geometry(B,rows,c,ts,named,b,discount_gate(B,rows,c,named))
    ready=not(z['interior'] or z['counts']['named_placement'] or z['counts']['ordinary_placement'][0]);ss=[]
    if ready:
        ss=[scan(ts,k,Z,U[i+1],z['merged'][i],1_000_001,128,cap,z['geometry_order_pairs'][i],False,True,True) for i,(k,Z) in enumerate(b)]
    return dict(scope=[2,6,2,719850697,36,p,e],geometry_counts=z['counts'],ready=ready,scans=ss,
                closed=ready and all(not(x['guarded'] or x['oversize'] or x['divisors']) for x in ss))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('e',type=int,choices=tuple(CAP))
    p.add_argument('--classes',type=int);p.add_argument('--check',action='store_true');a=p.parse_args()
    cap=CAP[a.e] if a.classes is None else a.classes;assert 1<=cap<=5_000_000
    r=run(a.e,cap)
    if a.check:
        assert cap==CAP[a.e]
        assert r==json.loads(Path(__file__).with_name(f'X36CRT{a.e}Receipt.json').read_bytes())
    print(json.dumps(r,sort_keys=True))
