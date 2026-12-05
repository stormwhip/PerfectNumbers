"""Complete h48 secondary height fourteen with actual tertiary scope."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H48ExtraOwner import check as prove,P,get


def run(h=14):
    assert __debug__ and h in (6,14)
    _,q,v,ax,_=get(h);assert q==40043070799 and ax==({6:[2,4,6,8],14:[1,2,4]}[h])
    s=[12,48,P,2,q,h];o=[]
    for e in ax:
        z=prove(h,e,'tight');assert z['scope']==s+[v,e] and z['closed'];o.append(z)
    return dict(scope=s,owner=v,axis=ax,cases=o,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('h',type=int,choices=(6,14),nargs='?',default=14)
    p.add_argument('--check',action='store_true',required=True);a=p.parse_args()
    print(json.dumps(run(a.h),sort_keys=True),flush=True)
