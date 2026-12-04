"""Complete h52 P4 via exact Q and R covers with authenticated full σ(R²), σ(R⁴)."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52FourthPlan import SPECTRUM,FACT,run3,setup,run,P


def verify():
    assert __debug__
    _,_,q,es=setup(4,2);assert q==2381199103376877204150795161 and es==[1,2,4,5,6,8,9,10,12,13,14]
    for b in es:
        if b==2:continue
        z=run(4,b,'tight' if b in (6,8) else 'carrier');assert z['closed'] and z['scope']==[12,52,P,4,q,b]
        print(json.dumps(z,sort_keys=True),flush=True)
    for c in SPECTRUM:
        z=run3(c,'tight' if c in (2,4) else 'carrier');assert z['closed'] and z['scope']==[12,52,P,4,q,2,FACT[-1],c]
        if c in (2,4):
            assert z['free']==z['named']==z['interior']==0
            assert [x['stats'].get('crt',0) for x in z['carriers']]==([1980,914] if c==2 else [0,0])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,52,P,4],closed=True,whole_closed=False,secondary_owner=q,secondary_exhausted=es,
                tertiary_owner=FACT[-1],tertiary_exhausted=SPECTRUM,primary_remaining=[2,10],prior_required='Close52V1.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
