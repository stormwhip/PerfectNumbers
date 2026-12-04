"""Complete h58 P2 Q6 closure, finishing large compulsory tertiary height 2."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Third import run,state,P,Q,LARGE


def verify():
    assert __debug__
    _,_,q,es=state(2);assert es==[2,4,6] and q==Q[2]
    z=run(2,'both')
    assert z['scope']==[12,58,P,2,q,6,LARGE,2] and z['closed'] and z['free']==z['interior']==z['named']==0
    assert z['pairs']==[1148225,303009,0] and [c['stats'].get('crt',0) for c in z['rows']]==[21938,12565,0]
    assert all(c['complete'] and not c['open'] for c in z['rows'])
    print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,58,P,2,q,6],closed=True,whole_closed=False,tertiary_owner=LARGE,tertiary_exhausted=es,
                secondary_remaining=[2,4,8],prior_required=['Part58V2FourNext.py --check','H58Third.py --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
