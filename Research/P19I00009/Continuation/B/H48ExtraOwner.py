"""Exact h48 secondary owner spectra from cross-cell authenticated sigma factorizations."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48Nested import E,O,R,P,T,S,SHORT,F,K,initial,known,abund,reserve,screen,cost,accepts,output,project,carrier,Roles
from H52Tertiary import Q14,Q6R2,Q4R2,Q4R4,R4PEELS
from Tertiary60 import C,FACT
from Scope import registry


def get(e):
    r,q,es=initial(2); assert e in es;r[q]=e
    path={6:'H52Q6Prime.json',8:'H48PhiNinePrimes.json',14:'H52Q14Prime.json',18:'H48HighSupportPrimes.json'}.get(e)
    if path:
        old=O.owner_registry();g=registry((HERE/path,));O.owner_registry=lambda:lambda p:old(p) or g(p)
    f=Q14 if e==14 else K.get((2,e),())
    assert f or e in (8,18)
    if e==8:
        f=(3,7,21621577,3531409562053,3,18253,3587092867253703308779,20987761536210787157316952758752753941)
        assert prod(f)==R.C.sigma(q,8)
    if e==18:f=(19,6841,43283,123881426551123258337416607933)
    v=max(f) if e in (8,14,18) else C[e] if e in C else max(f)
    assert all(R.C.sigma(q,e)%p==0 and O.owner_registry()(p) for p in f)
    assert O.owner_registry()(v) and R.C.valuation(E.state(r)[2],v)==1
    return r,q,v,E.split(r,v),f


def check(e,k,mode):
    assert __debug__
    r,q,v,ax,f=get(e)
    if k is None:return [v,ax]
    assert k in ax;r[v]=k;_,out,D=E.state(r)
    if (e,k)==(8,2):
        base=O.owner_registry();add=registry((HERE/'H48Q8SquarePrime.json',));O.owner_registry=lambda:lambda n:base(n) or add(n)
        ex=(3,43,15486283,4177318477,198279518447897581,266207261627410622548092806268750524197)
    elif e==4 and k in (2,4):
        base=O.owner_registry();add=registry((HERE/('H52Q4R4Prime.json' if k==4 else 'H58LowFourthPrimes.json'),));O.owner_registry=lambda:lambda n:base(n) or add(n)
        ex=Q4R4 if k==4 else Q4R2
    else:ex=Q6R2 if (e,k)==(6,2) else (*FACT.get(v,{}).get(k,()),*(R4PEELS.get(k,()) if e==4 else ()))
    ex=tuple(x for x in ex if O.owner_registry()(x) and R.C.sigma(v,k)%x==0)
    if (e,k) in ((6,2),(8,2),(4,2),(4,4)):assert prod(ex)==R.C.sigma(v,k)
    hs=(*SHORT,378869,*F[2],*f,*ex);n=known(r,D,hs);s=[12,48,P,2,q,e,v,k]
    if abund(r,D,n)>2:return dict(scope=s,closed=True,why='abundance')
    if k%2==0:
        z=reserve(r,n)
        if z['closed']:return dict(scope=s,**z)
    tail={'own':(P,v),'tight':(P,q),'primary':(P,),'pair':()}[mode]
    ts=(T,S,*[x for x in tail if r[x]>R.C.valuation(out,x)])
    old,of=Roles.V.cost,Roles.V.fermat;Roles.V.cost,Roles.V.fermat=cost,accepts
    try:
        z=screen(r,ts,hs,layer='first')
        if z['closed'] or k%2:return dict(scope=s,**z)
        w=cost(r,ts,n,details=True)
        if w is None or w[0]<=R.B*w[1]:return dict(scope=s,**z)
        d=output(r,ts,n)
    finally:Roles.V.cost,Roles.V.fermat=old,of
    en,p,f,_,_=project(d); rr=dict(free=len(f),named=len(d['named_open']),interior=len(d['interior']))
    cs=[] if any(rr.values()) else [carrier(d,i,a,budget=350000) for i,a in enumerate(en) if a]
    return dict(scope=s,targets=ts,**rr,pairs=p,floor=z['floor'],carriers=[(u['complete'],u['open'],u['stats']) for u in cs],
                closed=not any(rr.values()) and all(u['complete'] and not u['open'] for u in cs))


if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('e',type=int);a.add_argument('k',nargs='*',type=int);a.add_argument('--mode',choices=('own','tight','primary','pair'),default='tight')
    a.add_argument('--seconds',type=int,default=90);a.add_argument('--worker',action='store_true');p=a.parse_args()
    if p.worker:
        k,=p.k;print(json.dumps(check(p.e,k,p.mode),sort_keys=True),flush=True)
    else:
        v,ax=check(p.e,None,p.mode);print(json.dumps(dict(owner=v,axis=ax)),flush=True)
        for k in p.k or ax:
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(p.e),str(k),'--mode',p.mode,'--worker']
            try:subprocess.run(cmd,check=True,timeout=p.seconds)
            except subprocess.TimeoutExpired:print(json.dumps(dict(height=k,status='TIMEOUT')),flush=True)
