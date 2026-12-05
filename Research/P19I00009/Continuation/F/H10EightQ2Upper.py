"""Cold h10 P8/Q2 upper tertiary complement, not a whole branch proof."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QDeep import ready,P,Q,test,fixed


def check():
    assert __debug__;r,z,s,h=ready(8,2);assert s['spectrum']==[1,2,4,5,6,8,9,10,12,13,14] and s['first_unaffordable']==31
    b={}
    for j in (8,9,10,12,13,14):
        w={**r,z:j};v=fixed(w,h,(P,Q,z)) if j%2 else test(r,z,j,h,(P,Q))
        assert v['closed'];b[j]=v.get('floor',v.get('why'));print(json.dumps(dict(scope=[12,10,P,8,Q,2,z,j],**v)),flush=True)
    assert b=={8:3070,9:'abundance',10:3236,12:3416,13:'odd',14:'abundance'}
    return dict(scope=[12,10,P,8,Q,2],split=s,bank=b,remaining=[1,2,4,5,6],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
