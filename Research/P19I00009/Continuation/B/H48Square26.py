"""Cold h48 secondary height 26: certified Phi3+Phi9 support prepayment."""
from argparse import ArgumentParser
from math import prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H48Nested as A
from Scope import registry


def run():
    assert __debug__
    old=A.initial; base=A.O.owner_registry; saved=A.K.get((2,26));g=registry((HERE/'H48PhiNinePrimes.json',))
    q=40043070799; f=(3,7,21621577,3531409562053); t=(3,18253,3587092867253703308779,20987761536210787157316952758752753941)
    assert prod(f)==q*q+q+1 and prod(t)==q**6+q**3+1
    def init(e):
        z=old(e); stock=A.O.owner_registry(); A.O.owner_registry=lambda:lambda n:stock(n) or g(n)
        assert all(A.O.owner_registry()(p) for p in (*f,*t));return z
    A.K[2,26]=(*(saved or ()),*f,*t); A.initial=init
    try:z=A.run(2,26,'primary')
    finally:
        A.initial,A.O.owner_registry=old,base
        if saved is None:del A.K[2,26]
        else:A.K[2,26]=saved
    assert z['scope']==[12,48,A.P,2,q,26] and z['closed'] and not (z['interior'] or z['exterior'])
    return z


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
