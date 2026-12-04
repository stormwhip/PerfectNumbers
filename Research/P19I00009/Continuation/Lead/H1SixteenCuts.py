"""Strict scaled-five lower bounds for four exact fixed-Euler v3=16 exponents."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H1GenericVectors import run
from H1ScaledPositive import weighted

FLOORS={276:3589,270:3559,262:3520,256:3491}


def check():
    assert __debug__
    z=run(1409,list(FLOORS),height=16,stronger=weighted(125))
    assert z['scope']==[18,1,16] and len(z['axis'])==174 and z['tail']==1372
    assert [(t['v5'],t['closed'],t['lower_floor']) for t in z['results']]==[(h,True,f) for h,f in FLOORS.items()]
    return dict(scope=z['scope'],tail=z['tail'],axis_size=len(z['axis']),cutoff=z['cutoff'],five_scale=125,closed=sorted(FLOORS),results=z['results'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
