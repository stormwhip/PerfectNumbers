"""Fourth authenticated owner on the last h48 fixed-Euler branch."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Euler import initial,P,E,O,R,T,S,SHORT,MORE,cost,accepts,Roles,known,screen,abund,Q2
from Scope import registry
FACT=(3405977881,271514802512981,185380228187041523986129053353165973703822441)


def run():
    r,q,es=initial(1);assert 2 in es;g=Q2[-1];r[q]=2
    assert 4 in E.split(r,g);r[g]=4
    assert prod(FACT)==R.C.sigma(g,4)
    old=O.owner_registry(); add=registry((HERE/'H48P1LastPrime.json',)); O.owner_registry=lambda:lambda p:old(p) or add(p)
    assert all(O.owner_registry()(p) for p in FACT)
    u=FACT[-1];a=E.split(r,u); cases=[]
    for h in a:
        rr={**r,u:h};_,out,D=E.state(rr); hints=(*SHORT,378869,*MORE[1],*Q2,*FACT); k=[12,48,P,1,q,2,g,4,u,h]
        ns=known(rr,D,hints);v=abund(rr,D,ns)
        if v>2:cases.append(dict(scope=k,closed=True,why='abundance'));continue
        ts=tuple(p for p in (T,S,g,u) if rr[p]>R.C.valuation(out,p))
        oldc,oldf=Roles.V.cost,Roles.V.fermat;Roles.V.cost,Roles.V.fermat=cost,accepts
        try:cases.append(dict(scope=k,**screen(rr,ts,hints,layer='first')))
        finally:Roles.V.cost,Roles.V.fermat=oldc,oldf
    return dict(scope=[12,48,P,1,q,2,g,4],owner=u,axis=a,cases=cases,remaining=[z['scope'][-1] for z in cases if not z['closed']])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=run()
    if a.check:assert not z['remaining'] and json.loads(json.dumps(z))==json.loads((HERE/'H48EulerLastReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True),flush=True)
