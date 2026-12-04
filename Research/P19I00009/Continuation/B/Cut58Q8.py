"""Complete h58 Q8: all twenty authenticated tertiary heights exhausted."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Tertiary import initial,run,P,Q
from Part58Low import PLAN
from Part58LowNext import PLAN as NEXT,AFTER


def verify():
    assert __debug__
    _,_,r,es=initial(8);assert r==3531409562053 and len(es)==20 and AFTER[8]==[2,4]
    old=[c for cs in PLAN[8].values() for c in cs]+[c for cs in NEXT[8].values() for c in cs]
    assert len(set(old))==len(old) and sorted(old+[2,4])==es
    for c,cr,ps,n in ((2,[33298,16610,0],[1788358,464194,0],23),
                      (4,[18615,5952,0,0],[966868,69871,0,0],21)):
        z=run(8,c,'tight');assert z['closed'] and z['scope']==[12,58,P,2,Q[2],8,r,c]
        assert z['free']==z['named']==z['interior']==0 and z['pairs']==ps and z['qcuts']==n
        assert [x['stats'].get('crt',0) for x in z['carriers']]==cr and all(x['complete'] and not x['open'] for x in z['carriers'])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,58,P,2,Q[2],8],closed=True,whole_closed=False,tertiary_owner=r,tertiary_exhausted=es,
                secondary_remaining=[2,4],prior_required='Part58LowNext.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
