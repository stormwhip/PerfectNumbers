"""Cold h52 P2/Q6 exact tertiary exclusion, leaving Q2/Q4/Q8."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Tertiary import OWNER,SPEC,run,P


def verify():
    assert __debug__ and SPEC[6]==[2,4,6,8]
    w=OWNER[6];sc=[12,52,P,2,40043070799,6]
    for c in SPEC[6]:
        z=run(6,c,'tight' if c in (2,4) else 'carrier');assert z['scope']==[*sc,w,c] and z['closed']
        if c==2:
            assert z['free']==z['named']==z['interior']==0 and z['qcuts']==19 and z['pairs']==[0,0]
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=sc,closed=True,whole_closed=False,tertiary_owner=w,tertiary_exhausted=SPEC[6],
                secondary_remaining=[2,4,8],prior_required='Part52Low.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
