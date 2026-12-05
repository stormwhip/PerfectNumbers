"""Complete h34 giant-square, primary-square, secondary-quartic branch."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H48ExtraOwner as A,H48QuarticLast as L
from H34Square import Q,scope,branch

V=1973499616798736848621
AX=[1,2,4,5,6,8,9,10,12,13,14,16,17]
WX=[1,2,4,5,6,8,9,10,12]
ZX=[1,2,4,5,6,8,9,10]


def run_task(task):
    stock=A.O.owner_registry
    try:
        b,_,n=branch(scope(),2);reg0=A.O.owner_registry();L.setup.cache_clear();r,s,g=L.setup();reg1=A.O.owner_registry()
    finally:A.O.owner_registry=stock
    A.O.owner_registry=lambda:lambda p:reg0(p) or reg1(p)
    try:return evaluate(task,b,n,r,s,g)
    finally:A.O.owner_registry=stock


def evaluate(task,b,n,r,s,g):
    k,e,h=task
    q=s[-4];assert q==40043070799 and s[-2]==V
    assert r.keys()-b.keys()=={q,V} and b.keys()-r.keys()=={Q}
    assert b[A.S]==34 and r[A.S]==48
    ar=b|{q:4};assert ar=={p:v for p,v in (r|{Q:2,A.S:34}).items() if p!=V}
    assert 4 in A.E.split(b,q) and A.R.C.valuation(A.E.state(ar)[2],V)==1
    actual=A.E.split(ar,V);assert actual==AX,actual
    sc=[12,34,Q,2,A.P,2,q,4]
    if k=='outer':
        old=A.get;A.get=lambda v:(ar.copy(),q,V,AX,(*g,*n)) if v==4 else old(v)
        try:
            if e==1:
                fixed=ar|{V:e};_,out,d=A.E.state(fixed);name=A.known(fixed,d,(*g,*n))
                targets=tuple(p for p in (A.T,A.S,Q,A.P,q,V) if fixed[p]>A.R.C.valuation(out,p));raw,w,*_=A.cost(fixed,targets,name,details=True)
                assert w==1 and raw>A.R.B
                z=dict(scope=[12,48,*sc[4:],V,e],closed=True,why='fixed_euler',floor=len(str(raw))-1)
            else:z=A.check(4,e,'own')
            assert z['scope']==[12,48,*sc[4:],V,e]
        finally:A.get=old
        z['scope']=sc+[V,e]
    else:
        st=ar|{V:2};assert A.E.split(st,L.W)==WX and A.E.split(st|{L.W:2},L.Z)==ZX
        old=L.setup;L.setup=lambda:(st,sc+[V,2],(*g,*n))
        try:z=L.test((e,h))
        finally:L.setup=old
        assert z['scope']==sc+[V,2,L.W,e]+([] if h is None else [L.Z,h])
    assert z['closed'],z
    return z


def run(workers):
    assert __debug__;s=[12,34,Q,2,A.P,2,40043070799,4]
    task=[('outer',e,None) for e in AX if e!=2]+[('inner',e,None) for e in WX if e!=2]+[('inner',2,e) for e in ZX]
    with ProcessPoolExecutor(workers) as pool:leaves=list(pool.map(run_task,task))
    assert len(leaves)==28 and all(z['closed'] for z in leaves)
    return dict(scope=s,owner=V,axis=AX,fourth=L.W,fourth_axis=WX,fifth=L.Z,fifth_axis=ZX,leaves=leaves,remaining=[],closed=True)

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.add_argument('--workers',type=int,default=3);a=p.parse_args()
    print(json.dumps(run(a.workers),sort_keys=True),flush=True)
