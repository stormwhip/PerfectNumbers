"""Complete exact h48 primary octic compulsory-owner split."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H48Nested import initial,run,P,OCTIC


def check():
    assert __debug__
    _,q,ax=initial(8);assert q==OCTIC[-1] and ax==[2,4,6,8,10]
    cases=[]
    for b in ax:
        z=run(8,b,'both');assert z['scope']==[12,48,P,8,q,b] and z['closed'];cases.append(z)
    return dict(scope=[12,48,P,8],owner=q,exhausted=ax,cases=cases,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
