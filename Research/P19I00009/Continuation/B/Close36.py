"""Whole (12,36) exclusion by a full seed factor and a primary complement."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H36Main import E,P,Q,setup,run
from Part36Euler import verify as close_euler


def verify():
    assert __debug__
    eur=close_euler();assert eur['owner']==Q and eur['remaining']==[2] and eur['exhausted']==[1]
    r={**setup(),Q:2}
    ps=E.split(r,P);assert ps==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24]
    for p in ps:
        z=run(q=2,p=p)
        assert z['scope']==[12,36,Q,2,P,p] and z['closed']
        if p%2:assert z['why']=='abundance'
        elif p==24:assert z['why']=='reserve' and z['mass_floor']==2402
        else:
            assert z['free']==z['interior']==z['named']==0 and all(a['complete'] and not a['open'] for a in z['carriers'])
            if p==2:
                assert z['pairs']==[217,0] and z['qcuts']==4
                assert [a['stats'].get('crt',0) for a in z['carriers']]==[216,0]
            else:assert not any(z['pairs'])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,36],closed=True,whole_closed=True,owner=Q,owner_heights=[1,2],
                primary_owner=P,primary_exhausted_at_owner_square=ps,remaining=[])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
