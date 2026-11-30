"""Small-prime abundance tax on top of the two-power p-adic ordinary tariff. Full Euler separated; no presumed size of small exponent."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from bisect import bisect_left
from collections import defaultdict
T=10**6
sieve=bytearray(b'\1')*(T+1);sieve[:2]=b'\0\0';
for z in range(2,isqrt(T)+1):
    if sieve[z]:sieve[z*z::z]=bytes(1+(T-z*z)//z)
ps=[n for n in range(5,T+1,2) if sieve[n]];sm=[n for n in ps if n<=14000];sm=[3]+sm
@cache
def children(r,h):
    z=sig(r,h);ds={};t=z
    for s0 in sm:
        if s0*s0>t:break
        if t%s0:continue
        b=vp(t,s0);ds[s0]=b;t//=s0**b
    if 1<t<=T and sieve[t]:ds[t]=1
    return ds,F(z,r**h)

def prove(h,K,qq,fixedq=False):
    p=1093 if h==256 else 398581;rr=((3,6),(p,256)) if h==256 else ((3,6),(1093,2),(p,h));fx,_,X,S,D,_=get_context(rr);caps={t:e-vp(S,t) for t,e in rr};exc=defaultdict(dict);assert all(D%r for r in ps) and (qq>T or fixedq and prime(qq) and qq not in fx and D%qq and qq%4==1)
    if fixedq:
        fx={**fx,qq:1};caps=dict(caps);caps[qq]=1
        for r in list(caps):
            if r!=qq:caps[r]-=vp((qq+1)//2,r)
        assert min(caps.values())>=0
    # Exact exceptional bank: if r^h<g^4 then its ordinary charge is not guaranteed >=sqrt(r^h). Enumerate all possible cheap r for h=2..H0 using prime orders; above H0 an exact maximum p-adic depth on each r is certified once.
    maxv=0
    for r in ps:
        if r in BAN or r in fx:continue
        k=next((j-1 for j in range(1,12) if pow(r,p-1,p**j)!=1),None);assert k is not None
        u=k+int(p<=B.bit_length()+1);maxv=max(maxv,u)
        for e in range(2,512,2):
            if r**e>=p**(4*u):break
            g=p**exact_supply(r,e,p,u)
            if r**e<g**4:exc[r][e]=True
        else:raise AssertionError('uncertified expensive exponent tail')
    ex=sorted(exc);Suf=[F(1)]*(len(ex)+1)
    for j in reversed(range(len(ex))):Suf[j]=Suf[j+1]*F(ex[j],ex[j]-1)
    assert T**280*X*D>B and D%3 and T**40>1; db=0;z=1
    while z<=D:z*=T;db+=1
    tail=F(T,T-280-db)*F(qq,qq-1);cap=10**K;nodes=0
    @cache
    def price(r,e):return max(F(1),F(r**e,p**(2*exact_supply(r,e,p,255))))
    def dfs(known,need,bill,ab,minimum):
        nonlocal nodes
        nodes+=1
        if ab>=2:return
        if any(t in BAN for t in need) or any(need.get(t,0)>c for t,c in caps.items()) or any(need.get(t,0)>a for t,a in known.items()):return
        pending=sorted(set(need)-known.keys()-fx.keys());
        if any(t<minimum for t in pending):return
        forced=bool(pending);scan=[max(pending)] if forced else (*ps[bisect_left(ps,minimum):bisect_left(ps,10001)],10001)
        for r in scan:
            if not forced:
                if r in BAN or r in fx or r in known:continue
                t=bill*r;k=0
                while t<=cap:k+=1;t*=r
                if ab*tail*F(r,r-1)**k*Suf[bisect_left(ex,r)]<2:break
                if r==10001:raise ArithmeticError(('survivor',known,nodes))
            e=max(2,(need.get(r,0)+1)//2*2);limit=max(exc.get(r,{}),default=0)
            while e<=limit or bill*r**(e//2)<=cap:
                cost=price(r,e)
                if bill*cost<=cap:
                    ds,f=children(r,e);ne=need.copy()
                    for y,v in ds.items():ne[y]=ne.get(y,0)+v
                    dfs({**known,r:e},ne,bill*cost,ab*f,minimum if forced else r+1)
                e+=2
    dfs({},{},F(1),F(S,X),5);print('premium',h,K,'Euler>=',qq,'nodes',nodes,'exceptions',len(exc),'maxdepth',maxv,flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);prove(*map(int,sys.argv[1:]))
