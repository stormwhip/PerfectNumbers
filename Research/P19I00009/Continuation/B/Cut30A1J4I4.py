"""Cold h30 A1/P2/J4/I4 using complete authenticated sigma factorization."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,JF,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,30,A,1,B.P,2,max(B.F[2]),4];i=max(JF[2,4]);z=run(1,'TSPJI',p=2,je=4,ie=4)
    assert z['why']=='fixed_euler' and z['floor']==2423
    emit(z,[*s,i,4]);return dict(scope=s,whole_closed=False,owner=i,exclusions=[4],owner_remaining=[6,10],prior_required='Part30A1J.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
