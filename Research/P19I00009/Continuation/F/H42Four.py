"""h42 L4 parent branch only; cold checks all Q4 and tertiary children."""
import json,sys
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42Nested import Q4,P,FACT,setup,registry,O,R,E,seed,evaluate
from Close64 import exact_split

M=14478365704311758434538313763043634507182080515049181507400563093558220503888137
F=(67,277,264631,M)


def setup4():
    setup();here=Path(__file__).resolve().parent
    r=registry((here/'H42Primes.json',here/'H42TertiaryPrimes.json'));O.owner_registry=lambda:r
    assert r(Q4) and all(r(q) for q in (*F,5,51551))
    assert 5*51551*Q4==R.C.sigma(P,4) and prod(F)==R.C.sigma(Q4,2)
    p=seed(42);assert 4 in E.split(p,P)
    rows={**p,P:4};sp=exact_split(rows,Q4,[2,4,6,8,10]);ch={**rows,Q4:2}
    sub=exact_split(ch,M,[1,2,4,5])
    assert sp['first_unaffordable']==22 and sub['first_unaffordable']==12
    return rows,sp,ch,sub


def scout(outer,inner):
    rows,sp,ch,sub=setup4()
    hints=(*FACT,5,51551,Q4,*F)
    a,b=[],[]
    for e in outer:
        assert e!=2 and e in sp['spectrum'];z=evaluate(rows,e,Q4,hints,(P,));print(json.dumps(dict(scope=[12,42,P,4,Q4,e],**z)),flush=True)
        if z['closed']:a.append(e)
    for e in inner:
        assert e in sub['spectrum'];z=evaluate(ch,e,M,hints,(P,Q4));print(json.dumps(dict(scope=[12,42,P,4,Q4,2,M,e],**z)),flush=True)
        if z['closed']:b.append(e)
    return dict(scope=[12,42,P,4],split=sp,outer=sorted(a),tertiary=dict(split=sub,closed=sorted(b)),
                closed=set(a)==set(sp['spectrum'])-{2} and sorted(b)==sub['spectrum'])

if __name__=='__main__':
    if sys.argv[1:]==['--check']:
        a=scout((4,6,8,10),[1,2,4,5]);assert a['closed'];print(json.dumps(a),flush=True)
    elif sys.argv[1:]:print(json.dumps(scout((),map(int,sys.argv[1:]))),flush=True)
    else:
        p,sp,ch,sub=setup4();print(json.dumps(dict(parent=sp,tertiary=sub)),flush=True)
