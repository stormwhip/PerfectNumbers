"""Cold exclude the fixed-Euler half of the two-height h36 owner split."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H36Main import E,Q,run,setup


def verify():
    z=run(q=1)
    assert z['scope']==[12,36,Q,1] and z['closed'] and z['why']=='fixed_euler' and z['floor']==2459
    print(json.dumps(z,sort_keys=True),flush=True)
    spectrum=E.split(setup(),Q)
    assert spectrum==[1,2]
    return dict(scope=[12,36],owner=Q,exhausted=[1],remaining=[2],whole_closed=False)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--check',required=True,action='store_true')
    parser.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
