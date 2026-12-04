"""Cold final Q4/G6 P complement, preserving P2 until independently excluded."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H32Joint as B
from Scope import registry
from Close32W2 import emit

PI=357327444123283055312762163240945366199150593274813763072145914469493423451406517365616631191234377945721
PS=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29]


def close_one(p):
    if p!=10:return B.run(4,p=p,g=6,mode='latest',paid=True)
    saved_setup,saved_known=B.setup,B.known
    auth=registry((Path(__file__).resolve().parent/'H32P10Prime.json',))
    old=B.O.owner_registry
    f=(23,5171,4872809107,PI)
    assert prod(f)==B.R.C.sigma(B.P,p) and auth(PI)
    def setup():
        r=saved_setup();stock=B.O.owner_registry()
        B.O.owner_registry=lambda:lambda a: auth(a) or stock(a)
        return r
    def more(rows,d,hints):
        assert rows[B.P]==p and all(B.O.owner_registry()(a) for a in f)
        return saved_known(rows,d,(*hints,*f))
    B.setup,B.known=setup,more
    try:return B.run(4,p=p,g=6,mode='latest',paid=True)
    finally:B.setup,B.known,B.O.owner_registry=saved_setup,saved_known,old


def verify():
    assert __debug__
    r={**B.setup(),B.Q:4,B.G:6}
    assert B.O.owner_registry()(B.P) and B.R.C.valuation(B.E.state(r)[2],B.P)==1 and B.E.split(r,B.P)==PS
    for p in PS:
        if p==2:continue
        emit(close_one(p),[12,32,B.Q,4,B.P,p,B.G,6])
    return dict(scope=[12,32,B.Q,4,B.G,6],whole_closed=False,primary_owner=B.P,primary_spectrum=PS,
                primary_remaining=[2],remaining=[4],alternate_owner=B.G,alternate_remaining=[6],prior_required='Cut32Q4H6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
