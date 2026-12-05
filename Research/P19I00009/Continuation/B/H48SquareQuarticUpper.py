"""Exact upper third-owner exponents under h48 primary square, secondary quartic."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48ExtraOwner import get,check,P


def run():
    assert __debug__;_,q,r,ax,_=get(4)
    assert q==40043070799 and r==1973499616798736848621 and ax==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20]
    s=[12,48,P,2,q,4];out=[];cuts=[1,5,9,10,12,13,14,16,17,18,20]
    for e in cuts:
        z=check(4,e,'tight');assert z['scope']==s+[r,e] and z['closed']
        if e==10:assert z['floor']==2605 and z['carriers'][0][2]['crt']==1256
        out.append(z)
    return dict(scope=s,owner=r,axis=ax,cut=cuts,remaining=[e for e in ax if e not in cuts],closed=False,leaves=out)

if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('--check',required=True,action='store_true');a.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
