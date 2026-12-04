"""Complete secondary height eighteen within h48's surviving primary square."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48ExtraOwner import check as prove,P,get


def run():
    assert __debug__
    _,q,v,ax,_=get(18);assert q==40043070799 and v==123881426551123258337416607933 and ax==[1,2,4,5,6,8,9]
    s=[12,48,P,2,q,18];o=[]
    for e in ax:
        z=prove(18,e,'tight');assert z['scope']==s+[v,e] and z['closed'];o.append(z)
        if e%2==0:assert not z['interior'] and not z['exterior'] and z['nonlin_floor']>2400
    assert [z.get('floor') for z in o]==[2805,2848,2920,2966,2979,3050,None]
    return dict(scope=s,owner=v,axis=ax,cases=o,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
