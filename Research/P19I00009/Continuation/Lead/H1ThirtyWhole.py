"""Strict exact final v3=30 case, after the preceding mandatory-five cuts."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1GenericVectors import run
from H1ScaledPositive import weighted


def check():
    assert __debug__
    scale=1048576; z=run(2401,[6],height=30,stronger=weighted(scale))
    assert z['scope']==[18,1,30] and z['cutoff']==2401 and z['tail']==1354 and len(z['axis'])==172
    assert [(x['v5'],x['closed'],x['lower_floor']) for x in z['results']]==[(6,True,2404)]
    return dict(scope=z['scope'],prior=[6],remaining=[],closed=True,five_scale=scale,proof=z['results'][0])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true',required=True);ap.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
