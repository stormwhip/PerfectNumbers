"""Complete h52 primary height 6; narrow proved secondary exact four heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Narrow import run,setup,P


def verify():
    assert __debug__
    _,_,q,es=setup(6,2);assert es==[2,4,6,8] and q==871207608053770672186963075373932247187645768110911
    for b in es:
        z=run(6,b,'tight' if b==2 else 'carrier');assert z['scope']==[12,52,P,6,q,b] and z['closed']
        if b==2:
            assert z['free']==z['interior']==z['named']==0 and z['pairs']==[1541656,526678,25539] and z['qcuts']==13
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[7840,3946,18]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,52,P,6],closed=True,secondary_owner=q,secondary_exhausted=es,whole_closed=False,
                primary_remaining=[1,2,4,10],prior_required='Cut52.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
