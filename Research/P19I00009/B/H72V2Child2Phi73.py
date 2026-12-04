"""Bounded direct and reciprocal order lifts for the final h72 Phi73 carrier."""
from bisect import bisect_left,bisect_right
from collections import Counter
from itertools import product
from math import gcd,lcm,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H72V2Child2 import authenticated_state
from H72V2Child2Euler import run as euler
from H72V4Free import compute as base
from Domain import R
from Linear import crt,part
from LargeOrder import lift
from PairedPrice import root

def screen(state,excluded):
    ts,gaps,raw,F,blocks=base(carrier=True,state=state)
    assert [d for ((_,d,_),_) in blocks]==[13,73]
    vals=[[p**j for j in range(g+1)] for p,g in zip(ts,gaps)]
    Qcap=R.B//F
    out=[]
    for ((source,d,Z),f),expected in zip(blocks,(136461,102009)):
        if d!=73:continue
        assert d==73 and part(source,d)%Z==0 and gcd(Z,2*d*source*prod(ts))==1
        assert all(gcd(p,2*d)==1 for p in ts)
        U=R.B//(F//(Z*f));assert min(ts)>U.bit_length()+1
        env={};pairs=single=0;skipped=0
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
                    if j in excluded:skipped+=1;continue
                    if 2*q*H>3*Z and U//q//Z<H:single+=1
                    env[key]=min(q,env.get(key,q))
        assert pairs==expected and pairs-skipped==100191
        stat=Counter();open_=[];budget=2000000
        from functools import cache
        @cache
        def roots(p,a,v):
            n=p**v
            return tuple(sorted(crt(1,2*d,y,n) for y in lift(p,a,v)))
        for ids,q in sorted(env.items()):
            active=[(p,v) for p,v in zip(ts,ids) if v];H=prod(p**v for p,v in active)
            assert active and all(p%d for p,v in active)
            W=U//q; bound=min(Z,W//Z if 2*q*H>3*Z else W)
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
                    if count<=0:continue
                    end=start+(count-1)*m
                    assert gcd(r,m)==1 and gcd(Z,m)==1
                    cr=Z*pow(r,-1,m)%m
                    cmin=(Z+end-1)//end; cmax=Z//start
                    c0=cr+max(0,(cmin-cr+m-1)//m)*m
                    nc=max(0,(cmax-c0)//m+1)
                    if not nc:stat['empty_reciprocal']+=1;continue
                    if min(count,nc)>1000 or stat['divisions']+min(count,nc)>20000:
                        open_.append((ids,start,end,m,c0,cmax));continue
                    stat['divisions']+=min(count,nc)
                    if count<=nc:
                        hits=[x for x in range(start,end+1,m) if Z%x==0]
                    else:
                        hits=[Z//y for y in range(c0,cmax+1,m) if Z%y==0]
                    for x in hits:open_.append((ids,x,x,m))
            if stat['crt']>budget:break
        z=dict(index=d,pairs=pairs,excluded_pairs=skipped,original_single_pairs=single,merged=len(env),stats=stat,
               complete=stat['crt']<=budget,remaining=open_,closed=stat['crt']<=budget and not open_)
        out.append(z)
    return out

if __name__=='__main__':
    result,=screen(authenticated_state(),set(euler()['excluded']))
    assert result['complete'] and result['closed'] and not result['remaining']
    if '--check' in sys.argv:assert json.loads(json.dumps(result))==json.loads((H/'H72V2Child2Phi73Receipt.json').read_bytes())
    print(json.dumps(result,sort_keys=True,separators=(',',':')))
