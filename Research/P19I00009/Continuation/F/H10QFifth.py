"""Deeper exact h10 P8/Q2/D4 fourth and fifth owner splits."""
import json,sys
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QDeep import ready,P,Q,G24,E,O,R,registry,exact_split,test,fixed

F=(2,3,3,191,691,140729,187357892472388197587421042208034653253951811332440871101455474935815396897579179288737818155653291)
U,V=G24[-1],F[-1]


def setup():
    r,z,s,h=ready(8,2);assert 4 in s['spectrum']
    d=Path(__file__).resolve().parent;reg=registry(tuple(d/n for n in ('H10Primes.json','H54NestedPrimes.json','H10LowPrimes.json','H10Q4Primes.json','H10QDeepPrimes.json','H10QFifthPrimes.json')));O.owner_registry=lambda:reg
    assert all(reg(x) for x in F) and prod(F)==U+1
    w={**r,z:4};a=exact_split(w,U,E.split(w,U));assert a['spectrum']==[1,2] and a['first_unaffordable']==7
    x={**w,U:1};b=exact_split(x,V,E.split(x,V));return r,z,w,a,x,b,(*h,*F)

if __name__=='__main__':
    r,z,w,a,x,b,h=setup();print(json.dumps(dict(fourth=a,fifth=b)),flush=True)
    for j in map(int,sys.argv[1:]):
        if j in b['spectrum']:
            v=fixed({**x,V:j},h,(P,Q,z,U,V));sc=[12,10,P,8,Q,2,z,4,U,1,V,j]
        else:
            assert j in (0,1);v=test(w,U,2,h,(P,Q,z)) if j==0 else fixed(x,h,(P,Q,z,U));sc=[12,10,P,8,Q,2,z,4,U,2 if j==0 else 1]
        print(json.dumps(dict(scope=sc,**v)),flush=True)
