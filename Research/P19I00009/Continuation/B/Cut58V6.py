"""Complete h58 P6 primary exclusion via the exact three-height mandatory A split."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Narrow import P,initial,check
from Cut58Carrier import AFTER


def verify():
    assert __debug__ and 6 in AFTER
    _,_,q,es=initial(6)
    assert q==871207608053770672186963075373932247187645768110911 and es==[2,4,6]
    for b,steps in ((2,[2330,1666,0]),(4,[0,0,0]),(6,[0,0,0])):
        z=check(6,b);assert z['scope']==[12,58,P,6,q,b] and z['closed']
        assert z['free']==z['named']==z['interior']==0 and all(r['complete'] and not r['open'] for r in z['carriers'])
        assert [r['stats'].get('crt',0) for r in z['carriers']]==steps
        print(json.dumps(z,sort_keys=True),flush=True)
    left=sorted(set(AFTER)-{6});assert left==[1,2,4,10]
    return dict(scope=[12,58,P,6],closed=True,secondary_owner=q,secondary_exhausted=es,
                primary_remaining=left,whole_closed=False,prior_required='Cut58Carrier.py --check')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
