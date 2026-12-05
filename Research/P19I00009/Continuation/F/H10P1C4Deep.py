"""h10 P1/C4 exact complete minimum tertiary sigma products."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10P1C4 import ready,P,C,E,O,R,registry,exact_split,fixed

F2=(7,168170011,438404729826172126974380372856289999471589532966046919720939989510751816716271954569)
F4=(5,431,123593711058229442439148225829674857216536323301655340166488961309027588960369088608823301765947947092092854332773210978032663315434384934167685384841691054789956317001281813204366011)


def setup():
    r,z,s,h=ready();d=Path(__file__).resolve().parent;rg=registry(tuple(d/n for n in ('H10Primes.json','H54NestedPrimes.json','H10P1C4Primes.json','H10P1C4DeepPrimes.json')));O.owner_registry=lambda:rg
    assert all(rg(a) for a in (*F2,*F4)) and prod(F2)==R.C.sigma(z,2) and prod(F4)==R.C.sigma(z,4)
    return r,z,s,(*h,*F2,*F4)

if __name__=='__main__':
    r,z,s,h=setup();print(json.dumps(s),flush=True)
    for j in map(int,sys.argv[1:]):
        assert j in s['spectrum'];w={**r,z:j}
        if j in (2,4):
            q=(F2 if j==2 else F4)[-1];a=exact_split(w,q,E.split(w,q));print(json.dumps(dict(scope=[12,10,P,1,C,4,z,j],fourth=a)),flush=True)
        u=fixed(w,h,(P,C,z));print(json.dumps(dict(scope=[12,10,P,1,C,4,z,j],**u)),flush=True)
