"""Cold replay the complete fixed-Euler P1 branch in f12 / h60."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mixed60 import P,Q,build_child,compute
from Close60V1012 import AFTER_1012
from Scope import R

EXPECTED={2:2403,4:None,6:2489,8:2562,10:2622,12:2688,14:None,16:2807,18:2865,
          20:2937,22:2991,24:None,26:3127,28:2618,30:2635,32:2675,34:None,36:2709,38:2735}
AFTER_1=(2,4)


def verify():
    assert __debug__
    q=Q[1]; assert R.C.sigma(q,2)==19*373*114425992166053993
    _a,_u,_d,_n,es=build_child(1,2)
    assert list(EXPECTED)==es==list(range(2,39,2))
    closed=[]
    for b,f in EXPECTED.items():
        z=compute(1,b,'pair' if b>=28 else 'last',first_only=True)
        assert z['scope']==[12,60,P,1,q,b] and z['closed']
        if f is None:assert z['why']=='abundancy'
        else:assert z['why']=='fixed_euler' and z['floor']==f
        closed.append(b);print(json.dumps(z,sort_keys=True),flush=True)
    assert closed==es and list(AFTER_1)==sorted(set(AFTER_1012)-{1})
    return dict(scope=[12,60],status='OPEN',whole_closed=False,primary_owner=P,
                closed_heights=[1],remaining=list(AFTER_1),secondary_owner=q,secondary_spectrum=es,
                prior_required='Close60V1012.py --check')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
