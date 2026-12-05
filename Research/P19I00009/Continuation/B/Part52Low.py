"""Close h52 primary2 secondary 10–18 after exact verified per-state prices."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Tertiary import run as child,OWNER,SPEC,P
from H52Narrow import run,setup


def verify():
    assert __debug__
    _,_,q,es=setup(2,2);assert q==40043070799 and es==list(range(2,41,2))
    for b,cuts in ((10,36),(12,37),(16,54),(18,61)):
        z=run(2,b,'tight');assert z['closed'] and z['scope']==[12,52,P,2,q,b] and z['qcuts']==cuts
        assert not any(z['pairs']) and z['free']==z['named']==z['interior']==0
        assert all(x['complete'] and not x['open'] for x in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True)
    w=OWNER[14];ss=SPEC[14];assert ss==[1,2,4]
    for c in ss:
        z=child(14,c);assert z['closed'] and z['scope']==[12,52,P,2,q,14,w,c]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,52,P,2],whole_closed=False,secondary_owner=q,secondary_closed=[10,12,14,16,18],
                secondary_remaining=[2,4,6,8],tertiary14=[w,ss],prior_required='Close52V10.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
