"""Cold h14 P2/Q1 and P8/Q1 exact fixed Euler subpartitions."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14Euler import setup_euler,price,P,Q,C


def check(e):
    assert __debug__;r,b,w,z=setup_euler(e)
    assert z['spectrum']==([2,4,6,8,10] if e==2 else [2,4,6,8]) and z['first_unaffordable']==(24 if e==2 else 17)
    hs=z['spectrum'] if e==8 else (6,8,10);done={}
    for h in hs:
        a=price({**w,C:h});assert a['closed'];done[h]=a.get('floor',a.get('why'));print(json.dumps(dict(scope=[12,14,P,e,Q,1,C,h],**a)),flush=True)
    assert done==({6:2688,8:3005,10:3292} if e==2 else {2:2629,4:3120,6:3243,8:'odd'})
    re=sorted(set(z['spectrum'])-set(done))
    return dict(scope=[12,14,P,e,Q,1],split=z,cut=done,remaining=re,closed=not re)

if __name__=='__main__':
    assert len(sys.argv)==3 and sys.argv[1]=='--check' and sys.argv[2] in ('2','8');print(json.dumps(check(int(sys.argv[2]))),flush=True)
