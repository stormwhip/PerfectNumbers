"""Complete exact h48 primary sextic compulsory-owner split."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H48Nested import initial,run,P


def check():
    assert __debug__
    _,q,ax=initial(6)
    assert q==871207608053770672186963075373932247187645768110911 and ax==[2,4,6,8]
    cases=[]
    for b in ax:
        z=run(6,b,'both');assert z['scope']==[12,48,P,6,q,b] and z['closed'];cases.append(z)
    assert cases[0]['floor']==2595 and not any(cases[0][k] for k in ('interior','named','free'))
    assert [s.get('crt',0) for ok,n,s in cases[0]['carriers'] if ok and not n]==[8088,2952,36]
    return dict(scope=[12,48,P,6],owner=q,exhausted=ax,cases=cases,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
