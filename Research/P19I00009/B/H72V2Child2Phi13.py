"""Bounded exact final secondary-two Phi13 exterior-carrier projection."""
from bisect import bisect_left,bisect_right
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
from math import gcd,lcm,prod
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child2 import authenticated_state
from H72V4Free import compute as base
from Domain import R
from LargeOrder import lift
from Linear import crt
from PairedPrice import root


def compute():
    assert __debug__
    state=authenticated_state();ts,gaps,raw,F,blocks=base(carrier=True,state=state)
    assert [d for ((_,d,_),_) in blocks]==[13,73]
    ((_,d,Z),f)=blocks[0];assert Z%d
    assert F%(Z*f)==0
    U=R.B//(F//(Z*f));Qcap=R.B//F
    assert min(ts)>U.bit_length()+1 and all(gcd(p,2*d)==1 for p in ts)
    pw=[[p**j for j in range(g+1)] for p,g in zip(ts,gaps)]
    env={};pairs=0;coords=set()
    for js in product(*(range(g+1) for g in gaps)):
        M=prod(a[j] for a,j in zip(pw,js));q=max(5,2*M-1)
        if q>Qcap or raw*q>R.B*M*M:continue
        threshold=2*q*q*raw/(3*R.B*M*M)
        lo=threshold.numerator//threshold.denominator+1;hi=(3*U-1)//(2*q*q)
        if lo>hi:continue
        for a,b in product(range(gaps[0]-js[0]+1),range(gaps[2]-js[2]+1)):
            A=pw[0][a]*pw[2][b];stop=gaps[1]-js[1]+1
            s=bisect_left(pw[1],(lo+A-1)//A,0,stop);t=bisect_right(pw[1],hi//A,0,stop)
            if t>s:coords.add(js);pairs+=t-s
            for v in range(s,t):
                key=(a,v,b);env[key]=min(env.get(key,q),q)
    @cache
    def roots(p,a,v):
        n=p**v
        return tuple(sorted(crt(1,2*d,y,n) for y in lift(p,a,v)))
    stats=Counter();remaining=[]; rmin=2*d+1
    items=sorted(env.items())
    for ix,(ids,q) in enumerate(items):
        H=prod(a[j] for a,j in zip(pw,ids));active=[(p,j) for p,j in zip(ts,ids) if j]
        assert active
        W=U//q; top=W//Z if 2*q*H>3*Z else W
        opts=[]
        for p,v in active:
            choices=[]
            for a in range(3,W.bit_length()+2,2):
                if (p-1)%a or rmin**(a-1)>W:continue
                rr=roots(p,a,v)
                if rr[0]<=min(top,root(W,a-1)):choices.append((a,rr))
            opts.append(choices)
        if any(not ch for ch in opts):stats['local_return_cuts']+=1
        for shape in product(*opts):
            e=lcm(*(a for a,_ in shape))-1
            if rmin**e>W:continue
            cap=min(top,root(W,e),Z);stats['order_shapes']+=1
            stages=sorted((bisect_right(rr,cap),p**v,rr) for (p,v),(_,rr) in zip(active,shape))
            if not stages[0][0]:continue
            partial=[(1,2*d)]
            for n,power,rr in stages:
                nxt=[]
                for x,m in partial:
                    for y in rr[:n]:
                        stats['crt']+=1
                        if stats['crt']>350000:break
                        r=crt(x,m,y,power)
                        if r<=cap:nxt.append((r,m*power))
                    if stats['crt']>350000:break
                if stats['crt']>350000:break
                partial=nxt
            if stats['crt']>350000:break
            for r,m in partial:
                lower=r+max(0,(rmin-r+m-1)//m)*m
                upper=r+(cap-r)//m*m
                if lower>upper:continue
                c=(Z*pow(r,-1,m))%m
                n=0
                for _ in range(4):
                    alo=(Z+upper-1)//upper;ahi=Z//lower
                    cl=c+((alo-c+m-1)//m)*m;ch=c+((ahi-c)//m)*m
                    if cl>ch:break
                    assert cl>0
                    lower=max(lower,r+(((Z+ch-1)//ch-r+m-1)//m)*m)
                    upper=min(upper,r+(Z//cl-r)//m*m)
                    if lower>upper:break
                else:
                    n=(upper-lower)//m+1; k=(ch-cl)//m+1
                    if min(n,k)>1000 or stats['divisions']+min(n,k)>20000:
                        remaining.append((ids,e,lower,upper,cl,ch,m));continue
                    stats['divisions']+=min(n,k)
                    valid=(x for x in range(lower,upper+1,m) if Z%x==0) if n<=k else (Z//x for x in range(cl,ch+1,m) if Z%x==0 and lower<=Z//x<=upper)
                    for x in valid:remaining.append((ids,e,x,x,Z//x,Z//x,m))
                    continue
                stats['reciprocal_cuts']+=1
        if stats['crt']>350000:break
    unfinished=[j for j,_ in items[ix:]] if stats['crt']>350000 else []
    return dict(scope=[72,2,2,13],pairs=pairs,coordinates=len(coords),merged=len(items),stats=stats,
                complete=not unfinished,remaining=remaining,unfinished=unfinished,
                closed=not (remaining or unfinished))

if __name__=='__main__':
    result=compute()
    if '--windows' not in sys.argv:
        for k in ('remaining','unfinished'):
            v=result[k];result[k]=len(v)
            result[k+'_sha256']=sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()
    print(json.dumps(result),flush=True)
