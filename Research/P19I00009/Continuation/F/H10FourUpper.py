"""Cold fixed upper five h10 P4/K subbranches."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10Four import ready,P,K,test


def check():
    assert __debug__;r,s,h=ready();assert s['spectrum']==[1,2,4,5,6,8,9,10] and s['first_unaffordable']==21
    b={}
    for e in (5,6,8,9,10):
        z=test(r,K,e,h,(P,));assert z['closed'];b[e]=z.get('floor',z.get('why'));print(json.dumps(dict(scope=[12,10,P,4,K,e],**z)),flush=True)
    assert b=={5:'abundance',6:2918,8:3266,9:'abundance',10:'mandatory'}
    return dict(scope=[12,10,P,4],split=s,closed_heights=b,remaining=[1,2,4],closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
