"""Cold exclude h32 Q2 V2 W1 via exact alternate G cover."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import E,R,Q,V,W,G,run,setup


def verify():
    assert __debug__
    r={**setup(),Q:2,V:2,W:1};gs=E.split(r,G)
    assert gs==list(range(2,25,2)) and R.C.valuation(E.state(r)[2],G)==1
    for g in gs:
        method='primary' if g in (8,12) else 'both'
        z=run(2,v=2,w=1,g=g,mode=method,paid=g in (6,8,12))
        assert z['closed'] and z['scope']==[12,32,Q,2,V,2,W,1,G,g]
        if g in (2,6,8,12):assert z['why']=='fixed_euler' and z['floor']>=2401
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,32,Q,2,V,2,W,1],closed=True,whole_closed=False,alternate_owner=G,alternate_heights=gs,
                prior_required='Part32V.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
