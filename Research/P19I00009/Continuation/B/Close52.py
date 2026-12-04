"""Whole (12,52) exclusion: bind staged complements and exhaust the final fourth to sixth axes."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import build,ACCEPTED
from Cut52 import FIXED,CARRIER,HARD
from Part52High import PLAN
from Part52Tertiary import DEEP
from H52Tertiary import OWNER,SPEC,FIFTH,R2W2,run,P
from H58Fourth import NEW
from H58Fifth import SIXTH_FACT
from Close52Last import line

PRIOR=['Mid.py --accepted','Cut52.py --check','Close52V6.py --check','Close52V1.py --check','Close52V4.py --check',
       'Part52High.py --check','Close52V10.py --check','Part52Low.py --check','Close52Q6.py --check','Close52Q4.py --check',
       'Part52Tertiary.py --check','Close52Q2R6.py --check','Close52Last.py --check']


def verify():
    assert __debug__
    _,_,ps=build(52,2)
    assert sorted([*ACCEPTED[52],*FIXED,*CARRIER,*HARD,1,2,4,6,10])==ps
    q=40043070799;qs=list(range(2,41,2));assert qs==sorted([*PLAN[2],10,12,14,16,18,6,4,8,2])
    r=OWNER[2];rs=SPEC[2];assert DEEP=={2:{1,2,4,6,8,10},8:{2}} and len(rs)==26
    w=NEW[2][0][-1];ws=list(range(2,19,2));u=R2W2[-1];us=FIFTH[2,2];assert len(us)==13
    v=SIXTH_FACT[-1];vs=[2,4,6,8,10,12]
    sc=[12,52,P,2,q,2,r,2,w]
    for a in ws[1:]:
        z=run(2,2,'fourth' if a in (6,8,10) else 'carrier',d=a)
        if a==6:
            assert z['pairs']==[86240,0,0] and z['qcuts']==25
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[5182,0,0]
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
        line(z,[*sc,a])
    for a in us:
        if a!=2:line(run(2,2,d=2,u=a),[*sc,2,u,a])
    for a in vs:
        z=run(2,2,d=2,u=2,sixth=a)
        if a==10:
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[0,0,0]
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
        else:assert z['why']=='abundance'
        line(z,[*sc,2,u,2,v,a])
    return dict(scope=[12,52],closed=True,whole_closed=True,primary_owner=P,primary_exhausted=ps,secondary_owner=q,
                secondary_exhausted=qs,tertiary_owner=r,tertiary_exhausted=rs,fourth_owner=w,fourth_exhausted=ws,
                fifth_owner=u,fifth_exhausted=us,sixth_owner=v,sixth_exhausted=vs,remaining=[],prior_required=PRIOR)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
