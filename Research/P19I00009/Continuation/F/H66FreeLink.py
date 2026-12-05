"""Retain exact q/r linkage for finite h66 free-emitter survivors; no wide scan."""
import json,sys
from collections import Counter
from functools import cache
from math import gcd,lcm,prod,isqrt
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H66Residual import free_projection,projection,C
from PrimeFilter import accepts
from Linear import crt,divisors,part


def link(data,windows,emitter,*,cap=20000):
    """All compatible exact q intervals, or a bounded still-open divisor test."""
    vec,e,r,_,s,qmin=emitter
    W=r**e;sig=C.R.C.sigma(r,e);pw=data['pw'];ts=data['ts'];X,D=data['X'],data['D']
    H=prod(ps[j] for ps,j in zip(pw,vec));assert sig%H==0 and gcd(r,X*D)==1
    Z=sig//H;capq=data['qcap']//W
    if not accepts(r):return dict(method='exact_rejection',closed=True)
    ix=Counter();remain=[]
    for ids,other,start,stop,lo,hi in windows:
        if other!=(vec[0],*vec[2:]) or not start<=vec[1]<stop:continue
        M=prod(ps[j] for ps,j in zip(pw,ids))
        ratio_cap=int(C.R.B*M*M*H*H/(data['raw']*W))
        hi=min(hi,capq,ratio_cap,Z)
        if hi<lo:ix['size']+=1;continue
        # For a divisor q of the full sigma, use the union of all possible
        # cyclotomic positions and preserve every ramified prime explicitly.
        for d in divisors(e+1)[1:]:
            N=gcd(Z,part(r,d))
            if N==1:continue
            for q in divisors(d)[1:]:
                if lo<=q<=hi and N%q==0 and q%4==1 and (q+1)%M==0:
                    remain.append((ids,d,'ramified',q));ix['ramified']+=1
            k=lcm(4,d);m=lcm(k,M)
            a=crt(-1,M,1,k);b=crt(-N,M,N,k)
            if a is None or b is None:continue
            l=lo+(a-lo)%m;u=hi-(hi-a)%m
            if u<l:continue
            for _ in range(4):
                c=(N+u-1)//u;c+=(b-c)%m
                v=N//l;v-=(v-b)%m
                if v<c:break
                L=(N+v-1)//v;U=N//c
                l=max(l,L+(a-L)%m);u=min(u,U-(U-a)%m)
                if u<l:break
            else:
                n=1+(u-l)//m;t=1+(v-c)//m
                if C.match_count(N,l,u,c,v,m)==0:ix['square_cut']+=1;continue
                if min(n,t)+ix['divisions']>cap:
                    remain.append((ids,d,'wide',n,t));continue
                vals=(q for q in range(l,u+1,m) if N%q==0) if n<=t else (N//z for z in range(c,v+1,m) if N%z==0 and l<=N//z<=u)
                ix['divisions']+=min(n,t)
                for q in vals:
                    if q==r or gcd(q,X*D)>1 or not accepts(q):continue
                    if tuple(C.R.C.valuation(q+1,p) for p in ts)!=ids:continue
                    remain.append((ids,d,'divisor',q));ix['divisor_integer']+=1
                continue
            ix['reciprocal_cut']+=1
    return dict(method='exact_q_divisibility',counts=ix,remaining=len(remain),sample=remain[:4],closed=not remain)


def run():
    data,env,windows,report=projection('PA',10000001)
    stats,remainders=free_projection(data,windows,floor=3)
    singleton=[w for w in remainders if len(w)==6 and w[2]==w[3]]
    print(json.dumps(dict(stage='finite_emitters',singleton=len(singleton),wide=len(remainders)-len(singleton))),flush=True)
    z=[]
    for w in singleton:
        ans=link(data,windows,w);z.append(ans)
        print(json.dumps(dict(stage='linked',index=len(z),**ans)),flush=True)
    return dict(scope=report['scope'],coarse_windows=len(windows),returns=stats['returns'],
                initial_remaining=len(remainders),singleton=len(singleton),
                singleton_cuts=sum(t['closed'] for t in z),details=z,
                wide=len(remainders)-len(singleton),closed=False)

if __name__=='__main__':print(json.dumps(run()),flush=True)
