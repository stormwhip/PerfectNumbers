"""h10 P2/Q5 fixed Euler mandatory support using scoped hints."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10TwoSmall import setup,P,Q,E,O,R
from H10QNest import Z3
from H10Fixed import fixed
from H10QDeep import ready as deep
from Close64 import exact_split


def stage():
    r,hh=setup(5);v,z,_,h=deep(2,2);assert z==Z3[-1] and all(O.owner_registry()(p) for p in hh if p!=2)
    s=exact_split(r,z,E.split(r,z));assert s['spectrum']==list(range(2,19,2)) and s['first_unaffordable']==38
    return r,z,s,(*h,*hh)

if __name__=='__main__':
    r,z,s,h=stage();print(json.dumps(s),flush=True)
    for j in map(int,sys.argv[1:]):
        assert j in s['spectrum'];a=fixed({**r,z:j},h,(P,Q,z));print(json.dumps(dict(scope=[12,10,P,2,Q,5,z,j],**a)),flush=True)
