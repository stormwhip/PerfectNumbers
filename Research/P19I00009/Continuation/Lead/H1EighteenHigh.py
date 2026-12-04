"""Further exact high five exponents in the fixed-Euler v3=18 scope."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H1GenericVectors import run
from H1ScaledPositive import weighted

FLOORS={280:3594,276:3574,270:3545,262:3506,256:3476,250:3447,238:3400,232:3396,226:3330,220:3305,210:3251,196:3183}


def check():
    assert __debug__
    z=run(1409,list(FLOORS),height=18,stronger=weighted(125))
    assert z['scope']==[18,1,18] and len(z['axis'])==174 and z['tail']==1370
    assert [(t['v5'],t['closed'],t['lower_floor']) for t in z['results']]==[(h,True,f) for h,f in FLOORS.items()]
    return dict(scope=z['scope'],tail=z['tail'],axis_size=len(z['axis']),cutoff=z['cutoff'],five_scale=125,closed=sorted(FLOORS),results=z['results'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
