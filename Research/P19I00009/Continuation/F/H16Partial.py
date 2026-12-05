"""Cold h16 partial exact multilevel partition."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H16Odd import ready,P,Q,test
from H16Euler import setup as euler,price,C


def check():
    assert __debug__
    p,a,c,b,h=ready();assert a['spectrum']==[2,4,6,8,10] and a['first_unaffordable']==24
    assert b['spectrum']==[1,2,4,5,6,8] and b['first_unaffordable']==17
    r,h2,z=euler();assert z['spectrum']==[2,4,6,8] and z['first_unaffordable']==17
    primary={};nested={};fixed={}
    for e in (8,10):
        w=test(p,P,e,h);assert w['closed'];primary[e]=w['floor'];print(json.dumps(dict(scope=[12,16,P,e],**w)),flush=True)
    for e in (4,5,6,8):
        w=test(c,Q,e,h,(P,));assert w['closed'];nested[e]=w.get('floor',w.get('why'));print(json.dumps(dict(scope=[12,16,P,2,Q,e],**w)),flush=True)
    for e in (4,6,8):
        w=price(r,h2,e);assert w['closed'];fixed[e]=w.get('floor',w.get('why'));print(json.dumps(dict(scope=[12,16,P,2,Q,1,C,e],**w)),flush=True)
    assert primary=={8:3154,10:3284} and nested=={4:'abundance',5:3086,6:3143,8:'mandatory'} and fixed=={4:2724,6:3127,8:'odd'}
    return dict(scope=[12,16],primary=a,secondary=b,tertiary=z,primary_closed=primary,nested_closed=nested,euler_closed=fixed,
                remaining=[[2,1,2],[2,2],[4],[6]],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
