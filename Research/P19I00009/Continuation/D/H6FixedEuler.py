"""Joint grouped prices for the fixed-Euler h6/P^6/Q^1 leaf."""
import argparse,json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H6Nested import P,Q,hints_for,more,prime,Scope,init
from LowF18 import B,T,S,VP,state,scope,sigma,exponents
import ManyTargets as M
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'A'))
from GroupedPrice import lower

R=18541317830942023710059413

def run(e=None):
    assert __debug__;init();Scope.O.owner_registry=lambda:prime
    rows=scope(6)|{P:6,Q:1}; hints=hints_for(6)+more(Q,1)+Scope.factors(6)
    z=sigma(Q,1)
    assert z==2*3**2*11*1207727*913756646297765269*R
    assert all(prime(q) for q in hints)
    c,tail,axis=exponents(rows,R,auth=prime)
    print(json.dumps(dict(scope=[18,6,P,6,Q,1],owner=R,tail=tail,axis=axis)),flush=True,file=sys.stderr)
    if e is not None:assert e in axis; rows[R]=e
    key=[18,6,P,6,Q,1,*(() if e is None else (R,e))]
    return price(rows,hints,key,(T,S,P,R))


def price(rows,hints,key,receivers):
    assert __debug__ and sum(e%2 for e in rows.values())==1
    Scope.O.owner_registry=lambda:prime
    X,Y,D=state(rows); named={p:VP(D,p) for p in set(hints)|set(M.O.primes(3000)) if D%p==0}
    assert all(prime(q) for q in named)
    U=D//prod(p**a for p,a in named.items())
    aa=prod(p for p,a in named.items() if a%2)
    # In the full candidate every named odd incoming exponent needs a distinct
    # extra factor p. An anonymous row can overlap only the block containing p.
    blocks=[gcd(U,sigma(q,k)) for q,k in rows.items()]
    base=B//(X*aa)
    cap=base//(D//max(blocks)) if prod(blocks)==U and all(gcd(a,b)==1 for i,a in enumerate(blocks) for b in blocks[:i]) else base
    if X*D*aa>B:return dict(scope=key,closed=True,reason='parity mass')
    ts=tuple(q for q in receivers if q in rows and rows[q]>VP(Y,q))
    assert {T,S}<=set(ts) and len(ts)==len(set(ts))
    old,small,high=M.ratio,M.small_rows,M.high
    def ratio(p,k,ts,gs,rs,out):
        if p not in named:
            c=VP(D,p)
            if k<c or X*(D//p**c)*p**k*aa>B:return None
        return old(p,k,ts,gs,rs,out)
    M.ratio=ratio
    M.small_rows=lambda ts,gs,k,b:small(ts,gs,k,min(b,cap))
    M.high=lambda q,g,b,d,eu:high(q,g,min(b,cap),d,eu)
    try:price,notes=lower(M,rows,ts,tuple(q for q in hints if q not in rows))
    finally:M.ratio,M.small_rows,M.high=old,small,high
    return dict(scope=key,closed=price is None or price>B,
                floor=None if price is None else len(str(int(price)))-1,notes=notes)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__); a.add_argument('e',type=int,nargs='?');a.add_argument('--check',action='store_true'); p=a.parse_args()
    z=run(p.e)
    if p.check:assert p.e is None and z['scope']==[18,6,P,6,Q,1] and z['closed'] and z['floor']==2529
    print(json.dumps(z,sort_keys=True))
