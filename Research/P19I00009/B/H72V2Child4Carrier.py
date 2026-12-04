"""Authenticated h72 primary 2 / secondary 4 exterior carrier windows."""
from bisect import bisect_left,bisect_right
from collections import Counter
from itertools import product
from math import lcm,prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H72V2Split import Q,prepare
from Domain import E,O,R,registry
from H72V4Free import compute as base
from Linear import crt
from LargeOrder import lift
from PairedPrice import root

FACTORS=(31,41,32251,954221,33306941,1973499616798736848621)


def authenticated(project):
    parent,ts,hints,heights=prepare();assert 4 in heights
    old=O.owner_registry; previous=old()
    check=registry((HERE/'Packets/H72V2Child4Primes.json',))
    reg=lambda n:previous(n) or check(n)
    O.owner_registry=lambda:reg
    try:
        assert all(reg(p) for p in FACTORS) and prod(FACTORS)==R.C.sigma(Q,4)
        rows={**parent,Q:4};_,_,D=E.state(rows)
        assert all(D%p==0 and p not in rows for p in FACTORS)
        owners=tuple(sorted(p for p in set(hints)|set(FACTORS) if D%p==0))
        return project((rows,ts,owners))
    finally:
        O.owner_registry=old


def screen(state):
    ts,gaps,raw,F,blocks=base(carrier=True,state=state)
    assert [d for ((_,d,_),_) in blocks]==[13,73]
    vals=[[p**j for j in range(g+1)] for p,g in zip(ts,gaps)]
    Qcap=R.B//F
    out=[]
    for ((_,d,Z),f),expected in zip(blocks,(19275,4921)):
        assert Z%d
        U=R.B//(F//(Z*f));assert min(ts)>U.bit_length()+1
        env={};pairs=single=0
        for j in product(*(range(g+1) for g in gaps)):
            M=prod(x[a] for x,a in zip(vals,j)); q=max(5,2*M-1)
            if q>Qcap or raw*q>R.B*M*M:continue
            lo=2*q*q*raw/(3*R.B*M*M); low=lo.numerator//lo.denominator+1
            hi=(3*U-1)//(2*q*q)
            if low>hi:continue
            for a,b in product(range(gaps[0]-j[0]+1),range(gaps[2]-j[2]+1)):
                A=vals[0][a]*vals[2][b];stop=gaps[1]-j[1]+1
                l=bisect_left(vals[1],(low+A-1)//A,0,stop)
                h=bisect_right(vals[1],hi//A,0,stop)
                for v in range(l,h):
                    key=(a,v,b);H=A*vals[1][v];pairs+=1
                    if 2*q*H>3*Z and U//q//Z<H:single+=1
                    env[key]=min(q,env.get(key,q))
        assert pairs==expected
        stat=Counter();open_=[];budget=350000
        from functools import cache
        @cache
        def roots(p,a,v):
            n=p**v
            return tuple(sorted(crt(1,2*d,y,n) for y in lift(p,a,v)))
        for ids,q in sorted(env.items()):
            active=[(p,v) for p,v in zip(ts,ids) if v];H=prod(p**v for p,v in active)
            assert active and all(p%d for p,v in active)
            W=U//q; bound=W//Z if 2*q*H>3*Z else W
            rmin=2*d+1
            opts=[]
            for p,v in active:
                choices=[]
                for a in range(3,W.bit_length()+2,2):
                    if (p-1)%a or pow(rmin,a-1)>W:continue
                    rr=roots(p,a,v)
                    if rr[0]<=min(bound,root(W,a-1)):choices.append((a,rr))
                opts.append(choices)
            for shape in product(*opts):
                e=lcm(*(a for a,_ in shape))-1
                if pow(rmin,e)>W:continue
                cap=min(bound,root(W,e));stat['order_shapes']+=1
                stages=sorted((bisect_right(rs,cap),p**v,rs) for (p,v),(_,rs) in zip(active,shape))
                if not stages[0][0]:continue
                partial=[(1,2*d)]
                for k,n,rs in stages:
                    next_=[]
                    for x,m in partial:
                        for y in rs[:k]:
                            stat['crt']+=1
                            if stat['crt']>budget:break
                            r=crt(x,m,y,n)
                            if r<=cap:next_.append((r,m*n))
                        if stat['crt']>budget:break
                    if stat['crt']>budget:break
                    partial=next_
                if stat['crt']>budget:break
                for r,m in partial:
                    start=r+max(0,(rmin-r+m-1)//m)*m
                    count=max(0,(cap-start)//m+1)
                    if count>1000 or stat['divisions']+count>20000:
                        open_.append((ids,start,cap,m));continue
                    stat['divisions']+=count
                    for x in range(start,cap+1,m):
                        if Z%x==0:open_.append((ids,x,x,m))
            if stat['crt']>budget:break
        z=dict(index=d,pairs=pairs,original_single_pairs=single,merged=len(env),stats=stat,
               complete=stat['crt']<=budget,remaining=open_,closed=stat['crt']<=budget and not open_)
        print(json.dumps(z),flush=True);out.append(z)
    return out

if __name__=='__main__':
    result=authenticated(screen)
    print(json.dumps(dict(h=72,primary_height=2,secondary_height=4,carrier_closed=all(b['closed'] for b in result))),flush=True)
