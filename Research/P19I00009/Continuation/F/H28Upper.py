"""Cold h28 exact partial refinement excluding three of five primary heights."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H28 import setup,P,F,E,evaluate
from Roles import known


def check():
    assert __debug__
    p,s=setup();assert s['spectrum']==[1,2,4,5,6] and s['first_unaffordable']==13
    a={}
    for e in (4,5):
        z=evaluate(p,e,P,F);assert z['closed'];a[e]=z['floor'];print(json.dumps(dict(scope=[12,28,P,e],**z)),flush=True)
    w={**p,P:6};x,o,d=E.state(w);ns=known(w,d,F);empty=tuple(q for q in ns if not E.split(w,q))
    assert len(empty)==6 and 17970716453 in empty
    return dict(scope=[12,28],split=s,closed_heights=[4,5,6],bank=a,empty_mandatory_at6=empty,remaining=[1,2],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check']
    print(json.dumps(check()),flush=True)
