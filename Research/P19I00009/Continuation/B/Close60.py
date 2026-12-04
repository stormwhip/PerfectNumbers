"""Whole h60 closure, bound to staged cold complements; finish exact W and U covers."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import build,ACCEPTED,P,Q
from MidNext import BEFORE,CUTS,AFTER as A1
from Part60V2 import CARRIER,FIRST,REMAIN
from Tertiary60 import initial
from Part60Deep import PLAN
from H60Deep import run,spectrum,C,AFTER
from H58Fifth import FACT2

PRIOR=['Mid.py --accepted','MidNext.py --check','Close60V68.py --check','Close60V1012.py --check',
       'Close60V1.py --check','Close60V4.py --check','Part60V2.py --check','Part60Tight.py --check',
       'Tertiary60.py --accepted','Tertiary60Carrier.py --check','H60Lattice.py --check','Tertiary60Next.py --check',
       'H60LatticeMore.py 2 --check','H60LatticeMore.py 4 --check','Part60Deep.py --check']


def verify():
    assert __debug__
    _,_,ps=build(60,2)
    assert ps==sorted([*ACCEPTED[60],*BEFORE]) and list(A1)==sorted(set(BEFORE)-set(CUTS))
    assert set(A1)-{1,4,6,8,10,12}=={2}
    qs=list(range(2,39,2));assert qs==sorted([*CARRIER,*FIRST,*REMAIN]) and set(REMAIN)-{6,16,8,4}=={2}
    _,_,r,rs=initial(2);assert r==C[2] and {2,4,6,8}<set(rs)
    assert set(PLAN)|{(2,2)}=={(b,c) for b,hs in AFTER.items() for c in hs}
    w,ws=spectrum(2,2);assert w==45680782032831108670831 and ws==[2,4,6,8,10,12,14,16]
    sc=[12,60,P,2,Q[2],2,r,2,w]
    for a in ws[1:]:
        z=run(2,2,a,mode='own' if a==6 else 'carrier');assert z['scope']==[*sc,a] and z['closed']
        print(json.dumps(z,sort_keys=True),flush=True)
    u=FACT2[-1];us=[1,2,4,5,6,8,9,10,12,13,14]
    for a in us:
        z=run(2,2,2,u=a);assert z['scope']==[*sc,2,u,a] and z['closed']
        if a==2:
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[105976,51240,11] and z['qcuts']==4
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[2402,1698,0]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,60],closed=True,whole_closed=True,primary_owner=P,primary_exhausted=ps,
                secondary_owner=Q[2],secondary_exhausted=qs,tertiary_owner=r,tertiary_exhausted=rs,
                fourth_owner=w,fourth_exhausted=ws,fifth_owner=u,fifth_exhausted=us,remaining=[],prior_required=PRIOR)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
