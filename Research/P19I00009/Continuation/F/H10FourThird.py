"""Third-owner h10 P4/K1 and P4/K2 complete factorizations."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10Four import ready,P,K,E,O,R,registry,exact_split,test
from H10Fixed import fixed

A=(2,3,3,3,49665611232410442245880788484833908355198086932104455583)
B=(7,113553343,169351573,53433286843733145073339140589153790061615480239202770183344001471867258414604524772202914922903591)


def low(k):
    p,s,h=ready();assert k in (1,2) and k in s['spectrum']
    d=Path(__file__).resolve().parent;rr=registry((d/'H10Primes.json',d/'H54NestedPrimes.json',d/'H10FourPrimes.json',d/'H10FourLowPrimes.json'));O.owner_registry=lambda:rr
    assert all(rr(q) for q in (*A,*B)) and prod(A)==K+1 and prod(B)==R.C.sigma(K,2)
    r={**p,K:k};z=(A if k==1 else B)[-1];a=exact_split(r,z,E.split(r,z));return r,z,a,(*h,*A,*B)

if __name__=='__main__':
    k=int(sys.argv[1]);r,z,s,h=low(k);print(json.dumps(s),flush=True)
    for e in map(int,sys.argv[2:]):
        assert e in s['spectrum'];q=fixed({**r,z:e},h,(P,K,z)) if k==1 else test(r,z,e,h,(P,K));print(json.dumps(dict(scope=[12,10,P,4,K,k,z,e],**q)),flush=True)
