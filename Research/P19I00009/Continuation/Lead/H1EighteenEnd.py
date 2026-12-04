"""Prove the last nineteen high five-heights in the fixed Euler v3=18 branch."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H1GenericVectors import run
from H1ScaledPositive import weighted

AX=[148,150,156,160,162,166,168,172,178,180,186,190,192,198,216,222,228,252,258]


def check():
    assert __debug__;out=[]
    for h in AX:
        z=run(1301,[h],height=18,stronger=weighted(125))
        assert z['scope']==[18,1,18] and z['tail']==1370 and len(z['axis'])==174 and z['cutoff']==1301
        t,=z['results'];assert t['v5']==h and t['closed'];out.append(t)
    return dict(scope=[18,1,18],tail=1370,axis_size=174,cutoff=1301,five_scale=125,closed=AX,results=out)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
