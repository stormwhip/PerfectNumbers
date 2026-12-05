"""Cold h10 P2/Q4 three exact mandatory children."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QNest import low,P,Q,test


def check():
    assert __debug__;r,z,s,h=low(2,4);assert s['spectrum']==[2,4,6] and s['first_unaffordable']==14
    b={}
    for j in s['spectrum']:
        a=test(r,z,j,h,(P,Q));assert a['closed'];b[j]=a.get('floor',a.get('why'));print(json.dumps(dict(scope=[12,10,P,2,Q,4,z,j],**a)),flush=True)
    assert b=={2:'abundance',4:'abundance',6:3410}
    return dict(scope=[12,10,P,2,Q,4],split=s,bank=b,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
