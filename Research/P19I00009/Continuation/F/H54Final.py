"""Final h54 (L,M)=(2,2) exact third owner refinement."""
import argparse,json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H54Tight import E,FL2,HERE,L,M,O,R,evaluate,exact_split,nested,registry,root

J=2813260046548592054157355597
K=1281604243678043611
FM2=(3,7,7,73,17791,K,J)


def setup():
    assert __debug__
    p=root();parent,sp=nested(p);assert 2 in sp['spectrum']
    reg=registry((HERE/'H54Primes.json',HERE/'H54NestedPrimes.json',HERE/'H54FinalPrimes.json'))
    O.owner_registry=lambda:reg
    assert all(reg(q) for q in FM2) and prod(FM2)==R.C.sigma(M,2)
    rows={**parent,M:2}
    spec=exact_split(rows,J,[1,2,4,5,6,8,9,10,12,13]);assert spec['first_unaffordable']==28
    return rows,spec


def check():
    rows,sp=setup();print(json.dumps(sp),flush=True)
    covered=[];odd={1:2570,5:2896,9:3230,13:None}
    for e in sp['spectrum']:
        z=evaluate(rows,e,J,(*FL2,*FM2));assert z['closed'] and e not in covered
        if e in odd:
            if e==13:assert z['why']=='odd'
            else:assert z['why']=='fixed_euler' and z['floor']==odd[e]
        else:
            assert z['interior']==z['named']==z['free']==0
            if e==2:
                assert z['pairs']==[16762,0,0] and z['env']==[479,0,0] and z['indices']==[13,55,3]
                v,=z['carriers'];assert v['d']==13 and v['complete'] and not v['open'] and not v['remaining']
                assert v['stats']==dict(shape=578,crt=3010)
            else:assert not any(z['pairs']+z['env']) and not z['carriers']
        covered.append(e);print(json.dumps(dict(scope=[12,54,L,2,M,2,J,e],**z)),flush=True)
    assert covered==sp['spectrum']
    return dict(f=12,h=54,path=[2,2],tertiary=sp,covered=covered,closed=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('heights',type=int,nargs='*');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    if a.check:
        assert not a.heights
        print(json.dumps(check()),flush=True)
    else:
        rows,sp=setup();print(json.dumps(sp),flush=True)
        for e in a.heights:
            assert e in sp['spectrum']
            print(json.dumps(dict(scope=[12,54,L,2,M,2,J,e],**evaluate(rows,e,J,(*FL2,*FM2)))),flush=True)
