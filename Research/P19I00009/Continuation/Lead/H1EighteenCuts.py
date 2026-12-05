"""Additional exact positive-three height-18 mandatory-five cuts."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H1GenericVectors import run
from H1ScaledPositive import weighted

FIRST={36:2513,40:2420,42:2430,46:2449,48:2461,52:2479,58:2508,60:2519,66:2597,70:2584,72:2577,76:2598,
       78:2606,82:2626,88:2794,90:2667,96:2726,100:2714,102:2751,106:2766,108:2771,112:2840,118:2915,
       120:2831,126:2841,130:2895,136:2897,138:2900,142:2919}
SECOND={30:2459,22:2419,18:2513}


def check(which):
    assert __debug__
    a,b,ex=(1801,125,FIRST) if which=='initial' else (2001,4096,SECOND)
    z=run(a,list(ex),height=18,stronger=weighted(b))
    assert z['scope']==[18,1,18] and z['cutoff']==a and z['tail']==1370 and len(z['axis'])==174
    assert [(c['v5'],c['closed'],c['lower_floor']) for c in z['results']]==[(k,True,h) for k,h in ex.items()]
    return dict(scope=z['scope'],axis_size=len(z['axis']),tail=z['tail'],cutoff=a,five_scale=b,closed=sorted(ex),results=z['results'])


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('which',choices=('initial','low'));a.add_argument('--check',action='store_true',required=True);p=a.parse_args()
    print(json.dumps(check(p.which),sort_keys=True),flush=True)
