"""Complete fixed-Euler primary height one in the h48 second cell."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Euler import initial,run,third,P
from H48EulerLast import run as terminal


def check():
    assert __debug__
    _,q,ax=initial(1);assert ax==list(range(2,45,2)); cases=[]
    for h in ax:
        if h in (2,6):continue
        x=run(1,h,'latest');assert x['scope']==[12,48,P,1,q,h] and x['closed'];cases.append(x)
    for h in (2,6):
        g,es=third(h,None);expected=list(range(2,27,2)) if h==2 else [2,4,6,8]
        assert es==expected
        for b in es:
            x=third(h,b);assert x['scope']==[12,48,P,1,q,h,g,b]
            if (h,b)==(2,4):
                z=terminal();assert z['scope']==x['scope'] and not z['remaining'] and z['axis']==[2,4,6,8]
                assert json.loads(json.dumps(z))==json.loads((HERE/'H48EulerLastReceipt.json').read_bytes());x=z
            else:assert x['closed']
            cases.append(x)
    return dict(scope=[12,48,P,1],owner=q,exhausted=ax,closed=True,cases=cases)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
