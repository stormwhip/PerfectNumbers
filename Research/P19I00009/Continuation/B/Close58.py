"""Complete h58 closure: verify final six sixth-owner children and bind all exact ancestors."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import build,P,Q
from Cut58 import REMAIN as V0
from Cut58Carrier import BEFORE,AFTER
from Part58V2 import CARRIER,PRICES,LATTICE,RESIDUAL
from Part58Low import PLAN
from Part58LowNext import PLAN as NEXT
from H58Tertiary import initial
from H58Fourth import check_new
from H58Fifth import FACT2,SIXTH_FACT,fifth
from Part58Last import W_DONE,U_ALL

PRIOR=['Cut58.py --check','Cut58Next.py --check','Cut58Carrier.py --check','Cut58V6.py --check',
       'Cut58V1.py --check','Cut58V4.py --check','Cut58V10.py --check','Part58V2.py --check',
       'Part58V2Four.py --check','Part58V2FourNext.py --check','H58Third.py --check','Cut58Q6.py --check',
       'Part58Low.py --check','Part58LowNext.py --check','Cut58Q8.py --check','Cut58Q4R4.py --check',
       'Cut58Q4.py --check','Cut58R10.py --check','Cut58R68.py --check','Cut58R12.py --check',
       'Cut58R4.py --check','Part58Last.py --check']


def verify():
    assert __debug__
    _,_,ps=build(58,2);assert set(V0)<=set(ps) and set(V0)-{22,24,36}==set(BEFORE)
    assert set(AFTER)=={1,2,4,6,10} and set(AFTER)-{1,4,6,10}=={2}
    _,_,r,ts=initial(2);qs=list(range(2,39,2))
    # Every intermediate height claimed by the staged proof has exactly one home.
    cut=sorted(set(CARRIER)|set(PRICES)|set(LATTICE));qsets=[*cut,16,18,14,20,6,8,4,2]
    assert sorted(qsets)==qs and sorted(set(qs)-set(cut))==RESIDUAL
    first=[c for mode in PLAN[2].values() for c in mode];more=[c for mode in NEXT[2].values() for c in mode]
    assert sorted(first+more+[10,6,8,12,4,2])==ts
    w,ws=check_new(2);assert ws==[2,*W_DONE]
    u=FACT2[-1];v=SIXTH_FACT[-1];vs=[2,4,6,8,10,12]
    sc=[12,58,P,2,Q[2],2,r,2,w,2,u,2,v]
    for a in vs:
        z=fifth(2,rheight=2,sixth=a);assert z['scope']==[*sc,a] and z['closed']
        if a==10:
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[0,0,0]
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
        else:assert z['why']=='abundance'
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,58],closed=True,whole_closed=True,primary_owner=P,primary_exhausted=ps,
                secondary_owner=Q[2],secondary_exhausted=qs,tertiary_owner=r,tertiary_exhausted=ts,
                fourth_owner=w,fourth_exhausted=ws,fifth_owner=u,fifth_exhausted=U_ALL,
                sixth_owner=v,sixth_exhausted=vs,remaining=[],prior_required=PRIOR)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
