"""h42 L1 low secondary refinements (separate from frozen L9 dependency)."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H42Fixed as F
from H42Nested import registry,O
from Close64 import exact_split

Z=115934371945164255505828781610826688118252997103030947
NEW={8:(3,10477,Z),10:(8779,376876963)}


def setup():
    z=F.split(1);here=Path(__file__).resolve().parent
    r=registry(tuple(here/n for n in ('H42Primes.json','H42FixedPrimes.json','H42OnePrimes.json')));O.owner_registry=lambda:r
    assert all(r(q) for fs in NEW.values() for q in fs)
    assert prod(NEW[8])==F.Q**6+F.Q**3+1
    assert F.R.C.sigma(F.Q,10)%prod(NEW[10])==0
    return z


def price(e):
    data=setup();old=F.HINTS;F.HINTS=(*old,*NEW.get(e,()))
    try:return F.price(data,1,e)
    finally:F.HINTS=old


def child(h,heights,strict=False):
    _,_,d=setup();p=d[h][0]['rows'];q=Z if h==8 else F.F4[-1]
    s=exact_split(p,q,F.E.split(p,q));print(json.dumps(s),flush=True)
    if strict:assert h==8 and s['spectrum']==[2,4,6,8] and s['first_unaffordable']==18
    got={}
    for e in heights:
        assert e in s['spectrum'];r={**p,q:e};X,o,D=F.E.state(r);ns=F.known(r,D,(*F.HINTS,*NEW.get(h,())));
        ts=tuple(t for t in (F.T,F.S,q,F.Q) if F.V(o,t)<r[t]);old,oc=F.bank.fermat,F.bank.cost;F.bank.fermat,F.bank.cost=F.accepts,F.cost
        try:w=F.screen(r,ts,ns,layer='first')
        finally:F.bank.fermat,F.bank.cost=old,oc
        print(json.dumps(dict(scope=[12,42,F.P,1,F.Q,h,q,e],**w)),flush=True)
        if strict:assert w['why']=='fixed_euler' and w['closed']
        if w['closed']:got[e]=w.get('floor','parity')
    return dict(scope=[12,42,F.P,1,F.Q,h],split=s,bank=got,remaining=sorted(set(s['spectrum'])-set(got)),closed=list(got)==s['spectrum'])

if __name__=='__main__':
    if sys.argv[1:]==['--check-q8']:
        z=child(8,[2,4,6,8],True);assert z['closed'];print(json.dumps(z),flush=True)
    elif sys.argv[1:2] in (['--nested'],['--nested4']):
        print(json.dumps(child(8 if sys.argv[1]=='--nested' else 4,map(int,sys.argv[2:]))),flush=True)
    else:
        for e in map(int,sys.argv[1:]):print(json.dumps(price(e)),flush=True)
