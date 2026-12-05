"""Exact h26 P16 fraction and authenticated sigma cover."""
import sys,json
from math import prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26Abundance import setup as ab,evaluate as abound
from H26 import P,E,O,R,seed,registry
from H54Tight import evaluate
from Close64 import exact_split

F=(1126053575371,445626594111665531,51406281181326246618691,3120977874560951876768877836740029986972350670882454246016639028396568201283483437607844422623416198842194462034169039334649647344827473251)
Q=F[-1]


def setup():
    a,h=ab();p=Path(__file__).with_name('H26SixteenPrimes.json');r=registry((p,));O.owner_registry=lambda:r
    assert all(r(q) for q in F) and prod(F)==R.C.sigma(P,16)
    assert 16 in a['primary']['spectrum'];rows={**seed(26),P:16}
    return rows,(*h,*F),exact_split(rows,Q,E.split(rows,Q))

if __name__=='__main__':
    p,hints,s=setup();print(json.dumps(s),flush=True)
    strict=sys.argv[1:]==['--check']
    if strict:assert s['spectrum']==[2] and s['first_unaffordable']==7
    for e in ([2] if strict else map(int,sys.argv[1:])):
        assert e in s['spectrum'];a,ns=abound({**p,Q:e},hints)
        if a>2:z=dict(why='abundance',closed=True)
        else:
            try:z=evaluate(p,e,Q,hints,(P,))
            except AssertionError:z=dict(why='guard',closed=False)
        print(json.dumps(dict(scope=[12,26,P,16,Q,e],**z)),flush=True)
        if strict:
            assert z['closed'] and z['floor']==3043 and not any((z['interior'],z['named'],z['free'],*z['env']))
            print(json.dumps(dict(scope=[12,26,P,16],split=s,covered=[2],remaining=[],closed=True)),flush=True)
