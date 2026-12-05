"""Cold h30 A12 closes P5/P6/P8 after its exact primary high complement."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,12];p=B.P
    for e in (5,6,8):
        z=run(12,'TSAP',p=e)
        if e==5:assert z['why']=='abundance'
        else:assert (z['floor'],z['pairs'],z['qcuts'])=={6:(2719,[0,0,0],71),8:(2827,[0,0,0],0)}[e]
        emit(z,[*s,p,e])
    return dict(scope=s,whole_closed=False,owner=p,exclusions=[5,6,8],owner_remaining=[1,2,4],prior_required='Part30A12.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
