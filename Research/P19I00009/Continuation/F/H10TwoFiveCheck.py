"""Cold h10 P2/Q5 complete nine-child fixed Euler partition."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10TwoFive import stage,P,Q,fixed


def check():
    assert __debug__;r,z,s,h=stage();b={}
    for j in s['spectrum']:
        a=fixed({**r,z:j},h,(P,Q,z));assert a['closed'];b[j]=a.get('floor',a.get('why'));print(json.dumps(dict(scope=[12,10,P,2,Q,5,z,j],**a)),flush=True)
    assert b=={2:'abundance',4:2750,6:2688,8:'abundance',10:3059,12:'abundance',14:'abundance',16:3723,18:'mandatory'}
    return dict(scope=[12,10,P,2,Q,5],split=s,bank=b,leaves=9,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
