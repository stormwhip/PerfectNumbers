"""Cold scoped h18 exact upper primary cover."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H18 import setup,test,P,F,G


def check():
    assert __debug__
    p,sp,_,sec=setup();assert sp['spectrum']==[2,4,6,8,10,12] and sp['first_unaffordable']==27
    b={}
    for h in (8,10,12):
        r=test(p,P,h,(*F,*G));assert r['closed'];b[h]=r['floor'];print(json.dumps(dict(scope=[12,18,P,h],**r)),flush=True)
    assert b=={8:3038,10:3145,12:3437}
    return dict(scope=[12,18],primary=sp,closed_heights=[8,10,12],bank=b,remaining=[2,4,6],nested_P2=sec,closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
