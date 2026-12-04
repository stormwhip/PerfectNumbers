"""h28 P1 cold scoped secondary refinement; remaining Q2/Q6 are not closed."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H28Low import P,build,pr


def check():
    assert __debug__
    rows,sp,h,cut,remaining=build(1)
    assert sp['spectrum']==list(range(2,27,2)) and sp['first_unaffordable']==53 and cut==[4,14,24]
    prices={}
    for e in remaining:
        if e in (2,6):continue
        w=pr(rows,h,e);assert w['closed'];prices[e]=w.get('floor','parity');print(json.dumps(dict(scope=[12,28,P,1,e],**w)),flush=True)
    r=sorted(set(sp['spectrum'])-set(cut)-set(prices));assert r==[2,6]
    return dict(scope=[12,28,P,1],split=sp,abundance_closed=cut,bank=prices,remaining=r,closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check']
    print(json.dumps(check()),flush=True)
