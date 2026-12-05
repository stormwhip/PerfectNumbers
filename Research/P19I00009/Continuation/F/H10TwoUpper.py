"""Cold h10 P2 primary mandatory Q nine upper heights."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,test,P,Q,F,G1,G2


def check():
    assert __debug__;p,a,x,b,r,s=setup();assert s['spectrum']==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22] and s['first_unaffordable']==48
    b={}
    for j in (12,13,14,16,17,18,20,21,22):
        v=test(r,Q,j,(*F,*G1,*G2),(P,));assert v['closed'];b[j]=v.get('floor',v.get('why'));print(json.dumps(dict(scope=[12,10,P,2,Q,j],**v)),flush=True)
    assert b=={12:2653,13:2749,14:'abundance',16:2991,17:'abundance',18:3149,20:3331,21:3415,22:3487}
    return dict(scope=[12,10,P,2],split=s,bank=b,remaining=[1,2,4,5,6,8,9,10],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
