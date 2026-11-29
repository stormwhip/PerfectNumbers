"""Two-level ownership: a possibly supplying forced child either pays in full or opens its own Phi3."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SurplusTariff import *
from functools import cache

def tree(L2):
    K2=L2**2;S=primes(L2);valid=[p for p in S if p%3==1 and p not in BAN and all(geom(p,2)%b for b in BAN)]
    used=set();own={};marg=[];price={};depth2=0
    # Each auxiliary prime is certified and tested directly for non-membership in A.
    def eligible(t):return t not in used and t%3==1 and A%t!=0
    def forced4(t):return any(geom(t,2)%b==0 for b in BAN)
    def kids(t):
        z=geom(t,2)//3;ans=[]
        # Extract only small trial primes + prime leftover if trivially certified.
        for l in S:
            if l*l>z:break
            if z%l==0:
                ans.append(l)
                while z%l==0:z//=l
        if z>1 and (z<=L2**2 or z<3_000_000**2 and all(z%j for j in range(S[-1]+1,isqrt(z)+1))):ans.append(z)
        return ans
    for p in valid:
        cand=[t for t in factors(geom(p,2)//3,S) if eligible(t)];bonus=1;obs=[]
        for t in sorted(cand,key=lambda t:(forced4(t),t),reverse=True):
            if t in used or p*p*bonus>=K2:continue
            if forced4(t):z=t**4; ww=[]
            elif t>L2:
                # If t supplies b>=1 units, it costs >=t²*K^(b-1) and opens every w|Phi3(t).
                # If it supplies none, t² alone is obligatory and no grandchild is charged.
                v=1;ww=[]
                if p*p*bonus*t**2<K2*K2:
                    gs=[w for w in kids(t) if eligible(w) and w!=t and (forced4(w) or w>L2)]
                    for w in sorted(gs,key=lambda w:(forced4(w),w),reverse=True):
                        val=w**4 if forced4(w) else w**2//K2
                        if val>1:v*=val;ww.append(w)
                        if v>=K2 or p*p*bonus*t*t*v>=K2*K2:break
                z=min(t*t,t*t*v//K2)
            else:continue
            if z>1:
                used.add(t);used.update(ww);obs.extend([t,*ww]);bonus*=z;depth2+=bool(ww)
        if obs:own[p]=obs
        j=1;last=0
        while True:
            e=3**j-1;raw=p**(e-last)
            if raw>=K2 or any(geom(p,e)%b==0 for b in BAN):break
            if j==1:raw=min(K2,raw*bonus);price[p]=raw
            marg.append(raw);last=e;j+=1
    assert sum(len(v) for v in own.values())==len(used)
    vv=sorted(marg+[K2]*E)[:E];inn=[1,*accumulate(vv,int.__mul__)];ext=inn.copy()
    for p in own:
        alt=marg.copy();alt.remove(price[p]);alt.append(p*p)
        v=[1,*accumulate(sorted(alt+[K2]*E)[:E],int.__mul__)]
        ext=[min(a,b) for a,b in zip(ext,v)]
    tree.refprices=price
    return inn,ext,own,depth2

if __name__=='__main__':
    import sys,DeepPrefix as d
    L2=int(sys.argv[1]);R0=int(sys.argv[2]); M,O,own,n=tree(L2);d.tariff=lambda:M
    print('starts',len(own),n,flush=True)
    for s in range(710,750):
        h=d.bound(s,R0); outside=ext(min(lower_euler(3**s,1),lower_euler(3**s,2)),s,R0,O)
        if h or outside:print(s,h,outside,flush=True)
        if h>10**10 and outside:break
