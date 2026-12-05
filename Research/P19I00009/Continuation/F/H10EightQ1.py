"""Cold whole h10/P8/Q1 fixed Euler ten-leaf partition."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QDeep import ready,P,Q,fixed


def check():
    assert __debug__;r,z,s,h=ready(8,1);assert s['spectrum']==list(range(2,21,2)) and s['first_unaffordable']==44
    b={}
    for j in s['spectrum']:
        v=fixed({**r,z:j},h,(P,Q,z));assert v['closed'];b[j]=v.get('floor',v.get('why'));print(json.dumps(dict(scope=[12,10,P,8,Q,1,z,j],**v)),flush=True)
    assert b=={2:2681,4:'abundance',6:2687,8:3092,10:2931,12:3053,14:'abundance',16:3304,18:3423,20:'mandatory'}
    return dict(scope=[12,10,P,8,Q,1],split=s,bank=b,leaves=10,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
