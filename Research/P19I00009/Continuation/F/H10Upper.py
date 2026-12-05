"""Cold exact h10 primary cover above the six remaining low branches."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,test,P,F,G1,G2,R,O
from H10Fixed import fixed


def check():
    assert __debug__;p,a,_,_,_,_=setup();assert a['spectrum']==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22] and a['first_unaffordable']==46
    j=(5,31);assert all(O.owner_registry()(q) for q in j) and (P**4-P**3+P*P-P+1)%prod(j)==0
    h=(*F,*G1,*G2,*j);b={}
    for e in (5,9,12,13,14,16,17,18,20,21,22):
        r=fixed({**p,P:e},h,(P,)) if e==9 else test(p,P,e,h)
        if e!=9:assert r['closed']
        if r['closed']:b[e]=r.get('floor',r.get('why'))
        print(json.dumps(dict(scope=[12,10,P,e],**r)),flush=True)
    assert {e:n for e,n in b.items() if e!=9}=={5:'abundance',12:2596,13:2757,14:2899,16:2959,17:'abundance',18:3148,20:3453,21:3481,22:'mandatory'}
    return dict(scope=[12,10],primary=a,closed_heights=b,remaining=sorted(set(a['spectrum'])-set(b)),closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
