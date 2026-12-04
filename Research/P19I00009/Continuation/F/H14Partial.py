"""Cold exact f12/h14 upper and nested exclusions."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14 import setup,test,P,Q,F,G


def check():
    assert __debug__;p,a,c,b=setup()
    assert a['spectrum']==list(range(2,21,2)) and a['first_unaffordable']==44
    assert b['spectrum']==[1,2,4,5,6,8,9,10] and b['first_unaffordable']==24
    x={};y={}
    for e in (4,12,14,16,18,20):
        q=test(p,P,e,(*F,*G));assert q['closed'];x[e]=q.get('floor',q.get('why'));print(json.dumps(dict(scope=[12,14,P,e],**q)),flush=True)
    for e in (5,6,8,9,10):
        q=test(c,Q,e,(*F,*G),(P,));assert q['closed'];y[e]=q.get('floor',q.get('why'));print(json.dumps(dict(scope=[12,14,P,2,Q,e],**q)),flush=True)
    assert x=={4:'abundance',12:2700,14:'abundance',16:3066,18:3251,20:3560}
    assert y=={5:'abundance',6:2669,8:2995,9:'abundance',10:3319}
    return dict(scope=[12,14],primary=a,secondary=b,primary_closed=x,nested_closed=y,remaining=[[2,1],[2,2],[2,4],[6],[8],[10]],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
