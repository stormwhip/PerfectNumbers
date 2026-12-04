"""Cold exclude last Q6/G2/H6; the Q6/G6 branch is not counted here."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32After import run,B
from Close32W2 import emit


def verify():
    assert __debug__
    q,g,h=6,2,6
    z=run(q,g,h);s=[12,32,B.Q,q,B.G,g,B.H,h]
    assert z['pairs']==[126472,0,0,0] and z['qcuts']==7 and z['floor']==2567
    assert [a['stats'].get('crt',0) for a in z['carriers']]==[9346,0,0,0]
    emit(z,s)
    return dict(scope=s,closed=True,whole_closed=False,owner=B.Q,remaining=[4,6],alternate_owner=B.G,
                alternate_remaining={4:[2,6,8],6:[6]},prior_required='Part32H10.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
