"""Cold h30 A1/P2/J4 final I6 via authenticated partial cyclotomic peel."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Deep import A,B,P,J,I,T,S,case
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,1,P,2,J,4];z=case(((A,1),(P,2),(J,4),(I,6)),(T,S,P,J,I))
    assert z['why']=='fixed_euler' and z['floor']==2423
    emit(z,[*s,I,6]);return dict(scope=s,whole_closed=False,owner=I,exclusions=[6],owner_remaining=[],closed=True,j_remaining=[12],prior_required='Cut30A1J4I10.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
