"""Scoped cold h44 mandatory-owner scout."""
import argparse,json
from math import prod
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'B')]
from H54Tight import evaluate
from H54 import E,O,R,S,V,exact_split,registry
from Domain import seed
from Linear import part

L=2451318891495866449392418008691
FACT={3:(3,7,7,829,138739),5:(41,661,10547564603406781),
      9:(3,37,42003469,10191858769,101704394863),15:(151,220743661,L),45:(342451,)}
J=914037565935679220476531882878554843476259961876451957
K=2452241945971893839970429748911497155514168580261374287587003726932640265744300839552389571274021983151212991
OWN={2:(3,2191363,J),4:(5,31,41,151,15344171,K)}
FJ1=(2,41,47,237165948608116040601072102459407068883305646568877)
HINTS={q for fs in (*FACT.values(),*OWN.values(),FJ1) for q in fs}


def setup():
    assert __debug__
    reg=registry((HERE/'H44Primes.json',HERE/'H44NestedPrimes.json',HERE/'H44OddPrimes.json'));O.owner_registry=lambda:reg
    assert all(reg(p) for p in HINTS)
    for d,fs in FACT.items():
        if d==45:assert part(S,d)%prod(fs)==0
        else:assert part(S,d)==prod(fs)
    assert all(prod(fs)==R.C.sigma(L,e) for e,fs in OWN.items())
    assert prod(FJ1)==J+1
    parent=seed(44)
    sp=exact_split(parent,L,list(range(2,17,2)));assert sp['first_unaffordable']==34
    return parent,sp


def check():
    rows,sp=setup();ok=[];sub={}
    for e in sp['spectrum']:
        if e in (2,4):continue
        z=evaluate(rows,e,L,HINTS);assert z['closed']
        print(json.dumps(dict(scope=[12,44,L,e],**z)),flush=True);ok.append(e)
    for e,owner,expected,tail in ((2,J,[1,2,4,5,6,8],18),(4,K,[2,4],9)):
        parent={**rows,L:e};z=exact_split(parent,owner,expected);assert z['first_unaffordable']==tail
        excluded=[]
        for x in expected:
            if (e,x)==(2,2):continue
            t=evaluate(parent,x,owner,HINTS,(L,) if (e,x)==(2,1) else ());assert t['closed']
            print(json.dumps(dict(scope=[12,44,L,e,owner,x],**t)),flush=True);excluded.append(x)
        sub[e]=dict(split=z,closed=excluded)
    assert set(sp['spectrum'])-set(ok)=={2,4}
    assert set(sub[2]['split']['spectrum'])-set(sub[2]['closed'])=={2}
    assert sub[4]['closed']==sub[4]['split']['spectrum']
    return dict(f=12,h=44,primary=sp,primary_closed=sorted([4,*ok]),secondary=sub,remaining=[[2,2]],whole_cell=False)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('heights',type=int,nargs='*');ap.add_argument('--nested',type=int,choices=(2,4));ap.add_argument('--four',action='store_true');ap.add_argument('--check',action='store_true');a=ap.parse_args();assert not a.four or a.nested==2
    if a.check:
        assert not a.heights and not a.nested
        print(json.dumps(check()),flush=True)
        raise SystemExit
    rows,sp=setup();owner=L;prefix=[]
    if a.nested:
        assert a.nested in sp['spectrum'];rows[L]=a.nested;prefix=[L,a.nested]
        owner=OWN[a.nested][-1];sp=exact_split(rows,owner,E.split(rows,owner))
    print(json.dumps(sp),flush=True)
    for e in a.heights:
        assert e in sp['spectrum']
        print(json.dumps(dict(scope=[12,44,*prefix,owner,e],**evaluate(rows,e,owner,HINTS,(L,) if a.four else ()))),flush=True)
