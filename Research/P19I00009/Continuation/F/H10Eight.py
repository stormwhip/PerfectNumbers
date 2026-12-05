"""Exact h10 P8 split using P² and certified Phi9 divisors."""
import sys,json
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,Q,F,G1,G2,E,R,O,exact_split,test
from H14Eight import price

J=(3,95527,823573)

def ready():
    p,a,x,b,y,c=setup();assert 8 in a['spectrum']
    s=P**6+P**3+1
    assert all(O.owner_registry()(q) for q in J) and s%prod(J)==0 and s*prod(G2)==R.C.sigma(P,8)
    r={**p,P:8};v=exact_split(r,Q,E.split(r,Q));return r,v,(*F,*G1,*G2,*J)

if __name__=='__main__':
    p,a,h=ready();print(json.dumps(a),flush=True)
    for e in map(int,sys.argv[1:]):
        if e:assert e in a['spectrum'];z=test(p,Q,e,h,(P,))
        else:z=price(p,h)
        print(json.dumps(dict(scope=[12,10,P,8,*([Q,e] if e else [])],**z)),flush=True)
