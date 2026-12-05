"""Fourth/fifth mandatory axes on the last h48 square/quartic branch."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from math import gcd,prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48ExtraOwner import get,Q4R2,E,O,R,registry,P,T,S,known,abund,SHORT,F,reserve,cost,accepts,output,project,carrier,Roles

W=2003590789724758156981804477
Z=121221313020910547223800268589
WF=(3,7,181,181,523,1327,87223,795168181,Z)
Z1=(3907465547,800731,262957)
AED=(1,2,4,5,6,8,9,10,12,13,14)


@cache
def setup():
    r,q,v,ax,f=get(4);r[v]=2;old=O.owner_registry();g=registry((HERE/'H58LowFourthPrimes.json',));base=lambda p:old(p) or g(p)
    O.owner_registry=lambda:base
    assert all(base(p) for p in Q4R2) and prod(Q4R2)==R.C.sigma(v,2) and max(Q4R2)==W and E.split(r,W)==list(AED)
    y=prod(Z1);assert y*y>Z and (Z-1)%y==0 and all(base(p) for p in Z1)
    assert pow(2,Z-1,Z)==1 and all(gcd(pow(2,(Z-1)//p,Z)-1,Z)==1 for p in Z1)
    reg=lambda p:p==Z or base(p);O.owner_registry=lambda:reg
    assert all(reg(p) for p in WF) and prod(WF)==R.C.sigma(W,2) and R.C.valuation(E.state(r|{W:2})[2],Z)==1
    s=[12,48,P,2,q,4,v,2];extra=(*SHORT,378869,*F[2],*f,*Q4R2)
    return r,s,extra


def test(task):
    e,k=task;r,s,extra=setup();a=r|{W:e};s=s+[W,e];x=W
    if k is not None:
        assert e==2 and k in E.split(a,Z);a[Z]=k;s=s+[Z,k];x=Z;extra=(*extra,*WF)
    _,out,d=E.state(a);n=known(a,d,extra)
    if abund(a,d,n)>2:return dict(scope=s,closed=True,why='abundance')
    if not any(v%2 for v in a.values()):
        m=reserve(a,n)
        if m['closed']:return dict(scope=s,**m)
    t=tuple(p for p in (T,S,P,x) if a[p]>R.C.valuation(out,p));old=Roles.V.cost,Roles.V.fermat;Roles.V.cost,Roles.V.fermat=cost,accepts
    try:
        pr=cost(a,t,n,details=True)
        if pr is None:return dict(scope=s,closed=True,why='mandatory')
        if pr[0]<=R.B*pr[1]:return dict(scope=s,closed=False,why='raw')
        fl=len(str(int(pr[0]/pr[1])))-1
        if any(v%2 for v in a.values()):return dict(scope=s,closed=pr[1]==1,floor=fl,why='fixed_euler')
        z=output(a,t,n)
    finally:Roles.V.cost,Roles.V.fermat=old
    en,p,fr,_,_=project(z);rr=dict(free=len(fr),named=len(z['named_open']),interior=len(z['interior']));cs=[] if any(rr.values()) else [carrier(z,i,b,budget=350000) for i,b in enumerate(en) if b]
    return dict(scope=s,targets=t,**rr,pairs=p,floor=fl,carriers=[(u['complete'],u['open'],u['stats']) for u in cs],closed=not any(rr.values()) and all(u['complete'] and not u['open'] for u in cs))


def run(workers):
    assert __debug__;r,s,_=setup();ax=E.split(r|{W:2},Z);task=[(e,None) for e in AED if e!=2]+[(2,e) for e in ax]
    with ProcessPoolExecutor(workers) as p:rows=list(p.map(test,task))
    return dict(scope=s,owner=W,axis=list(AED),fifth=Z,fifth_axis=ax,leaves=rows,closed=all(z['closed'] for z in rows))

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');p.add_argument('--workers',type=int,default=3);p.add_argument('--fifth',action='store_true');a=p.parse_args()
    if a.fifth:
        r,_,_=setup();ax=E.split(r|{W:2},Z);print('axis',Z,ax,flush=True)
        with ProcessPoolExecutor(a.workers) as p:
            for z in p.map(test,[(2,e) for e in ax]):print(json.dumps(z,sort_keys=True),flush=True)
    else:
        z=run(a.workers);print(json.dumps(z,sort_keys=True),flush=True)
        if a.check:assert z['closed']
