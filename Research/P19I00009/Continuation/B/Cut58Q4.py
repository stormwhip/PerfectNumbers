"""Complete h58 Q4 by exact tertiary and nine fourth heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Fourth import initial,verify as leaf,P,Q
from H58Tertiary import initial as tert
from Part58Low import PLAN


def verify():
    assert __debug__
    _,_,f,es=initial(4);assert f==2003590789724758156981804477 and es==[1,2,4,5,6,8,9,10,12]
    _,_,r,ts=tert(4);assert r==1973499616798736848621
    old=[c for cs in PLAN[4].values() for c in cs];assert sorted(old+[2,4])==ts and len(ts)==13
    for d in es:
        mode='pair' if d%2 else 'tight' if d==2 else 'carrier'
        z=leaf(4,d,mode);assert z['scope']==[12,58,P,2,Q[2],4,r,2,f,d] and z['closed']
        if d==2:
            assert z['free']==z['interior']==z['named']==0 and z['pairs']==[714798,268904,0]
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[17542,10870,0]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,58,P,2,Q[2],4],closed=True,whole_closed=False,tertiary_owner=r,tertiary_exhausted=ts,
                fourth_owner=f,fourth_exhausted=es,secondary_remaining=[2],
                prior_required=['Cut58Q8.py --check','Cut58Q4R4.py --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
