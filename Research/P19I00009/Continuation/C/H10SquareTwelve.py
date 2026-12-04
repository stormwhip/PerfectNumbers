"""Cold exact mandatory-Euler cut for h10 P² daughter twelfth power."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10Euler as A,H10Square as B,Axis
from Scope import O,SIG,VP,state,B as LIMIT

R=952487421528158974411577317


def run():
    assert __debug__
    auth=B.registry();h,p,q=A.H,A.P,B.Q
    assert auth(R) and R in A.FACT[h][2] and SIG(p,2)%R==0
    old=Axis.prime,O.owner_registry;Axis.prime=auth; O.owner_registry=lambda:auth
    try:
        key,ex,rows,f,_=B.context(12,auth); X,out,D=state(rows)
        assert R not in rows and D%R==0
        c=VP(D,R); k=LIMIT//(X*D); raw=[]; e=c
        # Relax only whole-row abundancy and extra output: necessary size,
        # fixed oversupply and Euler restrictions survive. No assumption on
        # any other owner or anonymous factor is needed.
        while R**(e-c)<=k:
            if (e%2==0 or e%4==R%4==1) and all(VP(SIG(R,e),u)+VP(out,u)<=v for u,v in rows.items()):raw.append(e)
            e+=1
        assert raw==[1]
        z=Axis.exact(h,ex+((R,1),),f)
        assert z['scope']==key+[R,1] and z['closed'] and z['reason']=='exact fixed state'
        return dict(scope=key,owner=str(R),forced_heights=raw,naked_tail=e,terminal=z,closed=True)
    finally:Axis.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10SquareTwelveReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
