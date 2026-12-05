"""Cold h30 A1/P2/J4/I10 fixed Euler cut with narrow TSJI receivers."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,JF,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,1,B.P,2,max(B.F[2]),4];i=max(JF[2,4]);z=run(1,'TSJI',p=2,je=4,ie=10)
    assert z['why']=='fixed_euler' and z['floor']==2634
    emit(z,[*s,i,10]);return dict(scope=s,whole_closed=False,owner=i,exclusions=[10],owner_remaining=[6],prior_required='Cut30A1J4I4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
