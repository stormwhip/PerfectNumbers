"""The exact h48 mandatory secondary axis and seven paid height exclusions."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H48Nested import P,initial,run


def check():
    assert __debug__
    _,q,ax=initial(2); assert q==40043070799 and ax==list(range(2,43,2))
    heights=[12,32,34,36,38,40,42];s=[12,48,P,2,q];out=[]
    for e in heights:
        z=run(2,e,'primary');assert z['scope']==s+[e] and z['closed'];out.append(z)
    return dict(scope=s,axis=ax,closed_heights=heights,cases=out)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
