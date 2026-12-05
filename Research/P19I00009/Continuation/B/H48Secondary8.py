"""Whole secondary height eight within h48's surviving primary square."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H48ExtraOwner import check as prove,P,get


def run():
    assert __debug__
    _,q,v,ax,_=get(8);assert q==40043070799 and v==20987761536210787157316952758752753941 and ax==[1,2,4,5,6,8,9,10]
    s=[12,48,P,2,q,8];o=[]
    for e in ax:
        z=prove(8,e,'tight');assert z['scope']==s+[v,e] and z['closed'];o.append(z)
    assert o[1]['floor']==2760 and not any(o[1][k] for k in ('named','free','interior')) and o[1]['pairs']==[0,0]
    return dict(scope=s,owner=v,axis=ax,cases=o,closed=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
