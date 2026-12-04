"""Cold verify complete primary height four in f12/h60."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import P,Q,build,verify as check_leaf
from Close60V1 import AFTER_1
from Scope import E,O,R

SECOND=Q[4]
COVER={1:'latest',2:'both',4:'latest',5:'latest',6:'latest',8:'latest',9:'latest',
       10:'primary',12:'primary',13:'latest',14:'latest'}
AFTER_4=(2,)


def verify():
    assert __debug__
    parent,_,spectrum=build(60,4)
    assert 4 in AFTER_1 and 4 in spectrum
    D=E.state(parent)[2]
    assert O.owner_registry()(SECOND) and R.C.valuation(D,SECOND)==1
    spec=E.split(parent,SECOND);assert list(COVER)==spec
    for b,t in COVER.items():
        z=check_leaf(60,4,b,mode='carrier' if b==2 else 'first',target=t)
        assert z['closed'] and z['scope']==[12,60,P,4,SECOND,b]
        if b==2:
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[106107,0] and z['coord_cuts']==8
            assert [k['d'] for k in z['carriers']]==[13,61]
            assert all(k['complete'] and not k['open'] for k in z['carriers'])
            assert [k['stats'].get('crt',0) for k in z['carriers']]==[798,0]
        print(json.dumps(z,sort_keys=True),flush=True)
    assert sorted(set(AFTER_1)-{4})==list(AFTER_4)
    return dict(scope=[12,60],closed_heights=[4],remaining=list(AFTER_4),primary_owner=P,
                secondary_owner=SECOND,secondary_spectrum=spec,whole_closed=False,status='OPEN')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
