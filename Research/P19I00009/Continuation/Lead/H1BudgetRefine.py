"""General positive-three exact support budget; uses the audited h36 recurrence."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1Budget36 import run

H30={18:2449,36:2654,66:2465,70:2436,88:2474,96:2468,100:2400,102:2429,
     106:2427,108:2424,118:2718,126:2418,130:2455,138:2426,142:2429}

if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('three',type=int)
    ap.add_argument('five',type=int,nargs='+'); ap.add_argument('--cutoff',type=int,default=1301)
    ap.add_argument('--check',action='store_true')
    a=ap.parse_args()
    z=run(a.cutoff,a.five,height=a.three)
    if a.check:
        assert a.three==30 and a.cutoff==1301 and a.five==list(H30)
        assert z['scope']==[18,1,30] and z['tail']==1354 and len(z['axis'])==172
        assert [(q['v5'],q['lower_floor'],q['closed']) for q in z['results']]==[(e,s,True) for e,s in H30.items()]
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
