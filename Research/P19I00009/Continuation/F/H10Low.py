"""Exact three third-owner h10 minimum strata with offline prime evidence."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,C,Q,F,G1,G2,E,O,R,registry,exact_split,test
from H14Eight import price

Z1=(3,24963079,757490175088009819)
Z2=(2,29,149,509,188612356267930018001)
Z3=(3,7,7,73,17791,1281604243678043611,2813260046548592054157355597)


def low(i):
    p,a,x,b,y,c=setup();here=Path(__file__).resolve().parent
    rg=registry((here/'H10Primes.json',here/'H54NestedPrimes.json',here/'H10LowPrimes.json'));O.owner_registry=lambda:rg
    zz=(Z1,Z2,Z3);rr=((x,C,2),(y,Q,1),(y,Q,2));assert i in (1,2,3)
    for z,(r,q,e) in zip(zz,rr):assert all(rg(p) for p in z) and prod(z)==R.C.sigma(q,e)
    r,q,e=rr[i-1];w={**r,q:e};z=zz[i-1][-1];a=exact_split(w,z,E.split(w,z));h=(*F,*G1,*G2,*Z1,*Z2,*Z3)
    return w,z,a,h

if __name__=='__main__':
    i=int(sys.argv[1]);r,z,s,h=low(i);print(json.dumps(s),flush=True)
    for e in map(int,sys.argv[2:]):
        if not e:
            if i==1:
                from H10Fixed import fixed
                a=fixed(r,h,(P,C,z))
            else:
                p,a,x,b,y,c=setup();r,z,s,h=low(i);a=test(y,Q,1 if i==2 else 2,h,(P,))
        else:
            assert e in s['spectrum']
            if any(k%2 for k in r.values()):
                from H10Fixed import fixed
                a=fixed({**r,z:e},h,(P,C if i==1 else Q,z))
            else:a=test(r,z,e,h,(P,Q))
        print(json.dumps(dict(scope=[12,10,i,z,e],**a)),flush=True)
