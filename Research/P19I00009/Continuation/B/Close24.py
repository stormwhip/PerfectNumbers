"""Cold whole f=12 h=24: all three authenticated A heights, forced D² for A²."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H24Joint import B,A,D,PS,run
from Close32W2 import emit


def verify():
    assert __debug__
    for e,floor,pairs in ((4,2741,[0,0]),(6,3309,[0,0]),(2,2644,[120,0])):
        z=run(e,'TSD' if e==2 else 'TSA',d2=e==2)
        assert z['floor']==floor and z['pairs']==pairs
        if e==2:assert z['qcuts']==1 and not any(a['stats'].get('crt',0) for a in z['carriers'])
        emit(z,[12,24,A,e,*([D,2] if e==2 else [])])
    return dict(scope=[12,24],whole_closed=True,owner=A,owner_spectrum=PS,remaining=[],
                secondary_owner=D,secondary_scope=[12,24,A,2],secondary_spectrum=[2],secondary_remaining=[])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
