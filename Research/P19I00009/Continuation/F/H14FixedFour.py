"""Cold exclusion of h14 P2/Q1/L4 via four additional certified factors."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14Euler import setup_euler,price,P,Q,C


def check():
    assert __debug__
    r,b,w,z=setup_euler(2);assert z['spectrum']==[2,4,6,8,10] and z['first_unaffordable']==24
    a=price({**w,C:4});assert a['closed'] and a['floor']==2463 and a['owners']==17
    return dict(scope=[12,14,P,2,Q,1,C,4],**a)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
