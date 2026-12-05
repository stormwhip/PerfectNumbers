"""Cold h32 exclude Q2/V2/W2 and adjacent W4 with exact deeper owner covers."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H32Joint import E,R,Q,V,W,Z,X6,run,setup


def emit(z,sc):
    assert z['closed'] and z['scope']==sc
    if not z.get('why'):
        assert not (z['free'] or z['interior'] or z['named'])
        assert all(x['complete'] and not x['open'] for x in z['carriers'])
    print(json.dumps(z,sort_keys=True),flush=True)


def verify():
    assert __debug__
    r={**setup(),Q:2,V:2};ws=E.split(r,W)
    assert ws==[1,2,4,5,6,8,9,10,12,13,14,16,17] and R.C.valuation(E.state(r)[2],W)==1
    sc=[12,32,Q,2,V,2,W]
    z=run(2,v=2,w=4,mode='latest',paid=True)
    assert z['pairs']==[8267,0] and z['qcuts']==3 and [x['stats'].get('crt',0) for x in z['carriers']]==[3650,0]
    emit(z,[*sc,4])
    r[W]=2;zs=E.split(r,Z);assert zs==list(range(2,15,2)) and R.C.valuation(E.state(r)[2],Z)==1
    for e in zs[1:]:
        z=run(2,v=2,w=2,fifth=e,mode='primary',paid=True)
        emit(z,[*sc,2,Z,e])
    r[Z]=2;xs=E.split(r,X6);assert xs==[1,2,4,5,6,8,9,10,12] and R.C.valuation(E.state(r)[2],X6)==1
    for e in xs:
        z=run(2,v=2,w=2,fifth=2,sixth=e,mode='latest',paid=True)
        emit(z,[*sc,2,Z,2,X6,e])
    return dict(scope=sc[:-1],whole_closed=False,owner=W,spectrum=ws,closed_heights=[2,4],
                fifth_owner=Z,fifth_heights=zs,sixth_owner=X6,sixth_heights=xs,prior_required='Part32V.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
