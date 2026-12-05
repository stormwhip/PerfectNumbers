"""Cold h10/P8/Q2/D4 proof down to the exact unique fifth exponent."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10QFifth import setup,P,Q,U,V,test,fixed


def check():
    assert __debug__;r,z,w,a,x,b,h=setup();assert b['spectrum']==[2] and b['first_unaffordable']==7
    c=fixed({**x,V:2},h,(P,Q,z,U,V));assert c['closed'] and c['floor']==3439
    print(json.dumps(dict(scope=[12,10,P,8,Q,2,z,4,U,1,V,2],**c)),flush=True)
    d=test(w,U,2,h,(P,Q,z));assert d['closed'] and d['floor']==3182
    print(json.dumps(dict(scope=[12,10,P,8,Q,2,z,4,U,2],**d)),flush=True)
    return dict(scope=[12,10,P,8,Q,2,z,4],fourth=a,fifth=b,bank={'1,2':3439,2:3182},remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
