"""Exact h48 P-square, Q10 child split on its 96-digit mandatory owner."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Nested import initial,T,S,P,F,K,E,O,R,SHORT,known,abund,reserve,screen,cost,accepts,output,project,carrier,Roles


def run(e):
    assert __debug__
    r,q,es=initial(2);assert 10 in es;r[q]=10
    fs=K[2,10];assert prod(fs)==R.C.sigma(q,10) and all(O.owner_registry()(x) for x in fs)
    p=max(fs);ax=E.split(r,p);assert ax==[2,4]
    if e is None:return p,ax
    assert e in ax;r[p]=e;_,out,D=E.state(r);hs=(*SHORT,378869,*F[2],*fs);n=known(r,D,hs);sc=[12,48,P,2,q,10,p,e]
    a=abund(r,D,n)
    if a>2:return dict(scope=sc,closed=True,why='abundance')
    z=reserve(r,n)
    if z['closed']:return dict(scope=sc,**z)
    for ts in ((T,S,P,q),(T,S,P,p),(T,S,P)):
        ts=tuple(t for t in ts if r[t]>R.C.valuation(out,t));old,of=Roles.V.cost,Roles.V.fermat;Roles.V.cost,Roles.V.fermat=cost,accepts
        try:
            z=screen(r,ts,hs,layer='first');v=cost(r,ts,n,details=True)
            if z['closed']:return dict(scope=sc,targets=ts,**z)
            if v is None or v[0]<=R.B*v[1]:continue
            d=output(r,ts,n)
        finally:Roles.V.cost,Roles.V.fermat=old,of
        env,ap,f,_,_=project(d); k={a:len(b) for a,b in (('free',f),('interior',d['interior']),('named',d['named_open']))}
        c=[] if any(k.values()) else [carrier(d,i,h,budget=350000) for i,h in enumerate(env) if h]
        z=dict(scope=sc,targets=ts,**k,pairs=ap,floor=z['floor'],carriers=[(t['complete'],t['open'],t['stats']) for t in c],
                closed=not any(k.values()) and all(t['complete'] and not t['open'] for t in c))
        if z['closed']:return z
    return dict(scope=sc,closed=False,final=z)


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('n',type=int,choices=(2,4),nargs='?');a.add_argument('--check',action='store_true');p=a.parse_args()
    if p.n is not None:z=run(p.n)
    else:
        o,s=run(None);cs=[run(e) for e in s];z=dict(scope=cs[0]['scope'][:-2],owner=o,axis=s,cases=cs,closed=all(r['closed'] for r in cs))
    if p.check:assert z['closed'],z
    print(json.dumps(z,sort_keys=True),flush=True)
