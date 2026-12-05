"""Verify the h32 Q4/G8 cut by pricing the complete cubic factor."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H32Joint as B
from Close32W2 import emit


def verify():
    assert __debug__
    B.setup();saved=B.known
    f=(3,7,619,2389921,5011849,B.H)
    assert prod(f)==B.G**2+B.G+1 and all(B.O.owner_registry()(a) for a in f)
    def expanded(rows,d,hints):
        assert rows[B.G]==8
        return saved(rows,d,(*hints,*f))
    B.known=expanded
    try:z=B.run(4,g=8,mode='latest',paid=True)
    finally:B.known=saved
    s=[12,32,B.Q,4,B.G,8]
    assert z['pairs']==[100402,0,0,0] and z['qcuts']==8 and z['floor']==2621
    assert [a['stats'].get('crt',0) for a in z['carriers']]==[10056,0,0,0]
    emit(z,s)
    return dict(scope=s,closed=True,whole_closed=False,owner=B.Q,remaining=[4,6],alternate_owner=B.G,
                alternate_remaining={4:[2,6],6:[6]},prior_required='Cut32Q6H6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
