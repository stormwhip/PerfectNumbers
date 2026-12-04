"""Complete h52 P10 via alternate compulsory Φ53 divisor and its exact tertiary split."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Alt import run,FACT,SPEC,P,Q
from Part52High import PLAN


def verify():
    assert __debug__ and sorted(PLAN[10])==list(range(6,31,2))
    q=Q[10];w=FACT[2][-1];es=SPEC[2];assert es==list(range(2,29,2))
    for c in es:
        z=run(2,c);assert z['closed'] and z['scope']==[12,52,P,10,q,2,w,c]
        if c in (2,4):
            assert z['free']==z['named']==z['interior']==0
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,52,P,10],closed=True,whole_closed=False,primary_remaining=[2],
                secondary_owner=q,secondary_exhausted=list(range(2,31,2)),tertiary_owner=w,
                tertiary_exhausted=es,prior_required='Part52High.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
