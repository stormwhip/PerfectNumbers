"""Exact h34 square / primary-square / secondary-square, in 21+16 leaves."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from math import prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H48ExtraOwner as A,H58Fourth as H,H58Fifth as J
from H34Square import Q,scope,branch

V=3531409562053
L=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30]
W4=[2,4,6,8,10,12,14,16]
W6=[1,2,4,5,6]
F5=[2,4,6,8]


def evaluate(t):
    stock=A.O.owner_registry
    try:
        b,_,n=branch(scope(),2);reg0=A.O.owner_registry();r,q,v,_,f=A.get(2);reg1=A.O.owner_registry()
        assert q==40043070799 and v==V and r[A.S]==48 and b[A.S]==34
        r=b|{q:2};g=A.registry(tuple(A.HERE/p for p in ('H58LowFourthPrimes.json','H58R6Prime.json','H58FifthPrimes.json')))
        A.O.owner_registry=lambda:lambda p:reg0(p) or reg1(p) or g(p)
        assert A.R.C.valuation(A.E.state(r)[2],v)==1 and A.E.split(r,v)==L
        return leaf(t,r,q,v,(*f,*n))
    finally:A.O.owner_registry=stock


def leaf(task,r,q,v,hints):
    k,e,h=task;s=[12,34,Q,2,A.P,2,q,2,v,k];R=A.R.C;E=A.E;O=A.O
    if e is None:
        old=A.get;A.get=lambda a:(r.copy(),q,v,L,hints) if a==2 else old(a)
        try:z=A.check(2,k,'own')
        finally:A.get=old
        assert z['scope']==[12,48,*s[4:]];z['scope']=s
    else:
        assert k in (4,6);fs=H.SPEC[2][1] if k==4 else H.NEW[6][0];w=fs[-1];r=r|{v:k}
        assert prod(fs)==R.sigma(v,k) and all(O.owner_registry()(p) for p in fs) and R.valuation(E.state(r)[2],w)==1
        assert E.split(r,w)==(W4 if k==4 else W6)
        r[w]=e;s+=[w,e];hints+=fs;last=w
        if h is not None:
            assert (k,e)==(4,2);js=J.FACT;j=js[-1]
            assert prod(js)==R.sigma(w,e) and all(O.owner_registry()(p) for p in js) and R.valuation(E.state(r)[2],j)==1
            assert E.split(r,j)==F5;r[j]=h;s+=[j,h];hints+=js;last=j
        _,out,d=E.state(r);hints=(*A.SHORT,378869,*A.F[2],*hints);names=A.known(r,d,hints)
        if A.abund(r,d,names)>2:z=dict(closed=True,why='abundance')
        else:
            z=A.reserve(r,names) if not any(a%2 for a in r.values()) else dict(closed=False)
            if not z['closed']:
                t=tuple(p for p in (A.T,A.S,A.P,last) if r[p]>R.valuation(out,p));old=A.Roles.V.cost,A.Roles.V.fermat
                A.Roles.V.cost,A.Roles.V.fermat=A.cost,A.accepts
                try:
                    z=A.screen(r,t,hints,layer='first')
                    if not z['closed']:
                        d=A.output(r,t,names);env,pairs,free,*_=A.project(d);counts=dict(free=len(free),named=len(d['named_open']),interior=len(d['interior']))
                        scan=[] if any(counts.values()) else [A.carrier(d,i,x,budget=450000) for i,x in enumerate(env) if x]
                        z=dict(targets=t,floor=z['floor'],**counts,pairs=pairs,carriers=[(u['complete'],u['open'],u['stats']) for u in scan],closed=not any(counts.values()) and all(u['complete'] and not u['open'] for u in scan))
                finally:A.Roles.V.cost,A.Roles.V.fermat=old
        z['scope']=s
    assert z['closed'],z
    return z


def run(workers):
    assert __debug__;s=[12,34,Q,2,A.P,2,40043070799,2]
    tasks=[(k,None,None) for k in L if k not in (4,6)]+[(4,e,None) for e in W4 if e!=2]+[(4,2,h) for h in F5]+[(6,e,None) for e in W6]
    with ProcessPoolExecutor(workers) as pool:leaves=list(pool.map(evaluate,tasks))
    assert len(leaves)==37 and len({tuple(z['scope']) for z in leaves})==37
    return dict(scope=s,owner=V,axis=L,fourth_axes=[W4,W6],fifth_axis=F5,leaves=leaves,remaining=[],closed=True)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    print(json.dumps(run(a.workers),sort_keys=True),flush=True)
