"""Cold primary h52 cuts using the authenticated Φ53 small block and live P."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import build,verify,P,T,S,ACCEPTED

FIXED={5:2407,9:2521,13:2656,17:2841,21:2933,25:3094,29:3302,33:3368,37:3496}
CARRIER={14:4,16:3,18:3,20:4,22:3,24:4,26:4,28:3,30:3,32:4,34:5,36:3}
HARD={8:([727504,283979],8,[2216,1046]),12:([2315397,929235,215537],9,[2548,1228,54])}


def check():
    assert __debug__ and ACCEPTED[52]=={38:'reserve'}
    covered=set(FIXED)|set(CARRIER)|set(HARD)
    _,_,spec=build(52,2);assert len(spec)==29 and covered<set(spec)
    for a in sorted(covered):
        z=verify(52,a,mode='first' if a in FIXED else 'carrier')
        assert z['closed'] and z['scope']==[12,52,P,a] and z['targets']==(T,S,P)
        if a in FIXED:assert z['floor']==FIXED[a] and z['why']=='fixed_euler'
        else:
            assert z['free']==z['named']==z['interior']==0
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            if a in HARD:
                pairs,cuts,crts=HARD[a];assert z['pairs']==pairs and z['coord_cuts']==cuts
                assert [x['stats'].get('crt',0) for x in z['carriers']]==crts
            else:assert z['pairs']==[0]*CARRIER[a]
        print(json.dumps(z,sort_keys=True),flush=True)
    left=sorted(set(spec)-covered-{38});assert left==[1,2,4,6,10]
    return dict(scope=[12,52],whole_closed=False,owner=P,closed_heights=sorted(covered),
                prior_cuts=[38],remaining=left,prior_required='Mid.py --accepted')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
