"""Cold h30 A12/P1 exact fixed Euler price exclusion."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,12];z=run(12,'TSAP',p=1)
    assert z['why']=='fixed_euler' and z['floor']==2423
    emit(z,[*s,B.P,1]);return dict(scope=s,whole_closed=False,owner=B.P,exclusions=[1],owner_remaining=[2,4],prior_required='Part30A12More.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
