"""Exact h10 abundance/mandatory spectrum cuts."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,C,Q,F,G1,G2
from H14Scout import cheap


def check():
    assert __debug__;p,a,x,b,y,c=setup();h=(*F,*G1,*G2)
    proved=[{}, {}, {}]
    for i,(r,s,z) in enumerate(((p,a,P),(x,b,C),(y,c,Q))):
        for e in s['spectrum']:
            q=cheap({**r,z:e},h)
            if q['closed']:proved[i][e]=q['why']
    pp,p1,p2=proved
    if pp.get(1) or pp.get(2):raise AssertionError('Unexpected stronger primary branch cut')
    return dict(scope=[12,10],primary=a,euler=b,square=c,closed_heights=proved,remaining=[[e for e in z['spectrum'] if e not in w] for z,w in zip((a,b,c),proved)],closed=False)

if __name__=='__main__':print(json.dumps(check()),flush=True)
