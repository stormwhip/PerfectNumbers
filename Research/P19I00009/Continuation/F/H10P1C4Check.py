"""Cold h10 P1/C4 eight-leaf exact fixed Euler subbranch."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10P1C4Deep import setup,P,C,F2,E,exact_split,fixed


def check():
    assert __debug__;r,z,s,h=setup();assert s['spectrum']==[2,4,6,8,10,12] and s['first_unaffordable']==28
    b={};w={**r,z:2};q=F2[-1];a=exact_split(w,q,E.split(w,q));assert a['spectrum']==[2,4,6] and a['first_unaffordable']==14
    for j in (4,6,8,10,12):
        c=fixed({**r,z:j},h,(P,C,z));assert c['closed'];b[j]=c.get('floor',c.get('why'));print(json.dumps(dict(scope=[12,10,P,1,C,4,z,j],**c)),flush=True)
    d={}
    for j in a['spectrum']:
        c=fixed({**w,q:j},h,(P,C,z,q));assert c['closed'];d[j]=c.get('floor',c.get('why'));print(json.dumps(dict(scope=[12,10,P,1,C,4,z,2,q,j],**c)),flush=True)
    assert b=={4:3023,6:2572,8:3228,10:3129,12:3410} and d=={2:'abundance',4:2911,6:3391}
    return dict(scope=[12,10,P,1,C,4],third=s,fourth=a,bank=b,deep=d,leaves=8,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
