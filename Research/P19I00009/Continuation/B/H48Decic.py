"""Complete exact h48 primary decic compulsory-owner split."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H48Nested import initial,run,P,DECIC


def check():
    assert __debug__
    _,q,ax=initial(10);assert q==DECIC[-1] and ax==[1,2]
    cases=[]
    for b,f in ((1,2636),(2,2952)):
        z=run(10,b,'both');assert z['scope']==[12,48,P,10,q,b] and z['closed'] and z['floor']==f;cases.append(z)
    return dict(scope=[12,48,P,10],owner=q,exhausted=ax,cases=cases,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
