"""Three-high layer forces 5 high; lift its demand jointly onto the two remaining high rows."""
import sys,json,gzip
from pathlib import Path
from functools import cache
from math import gcd,isqrt,prod
from collections import Counter
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from ThreeHigh import *
from HighCaps import ords,val
@cache
def goods(r,h):
    p,X,D=get(h);out=[];pp=1;upper=B//(X*D) if D%r else B//X;banprod=prod(ban|{797161})
    maxk=0;k=0
    while pp*r*r<=upper:
        k+=2;pp*=r*r
        if k<4 or gcd((r*pp-1)//(r-1),banprod)!=1:continue
        out.append(k)
    return tuple(out)
@cache
def fsup(r,h):
    p,X,D=get(h);out={}
    if r==0:
        # allowing any generic row >T with sigma containing 5^k: must be 1 mod5, exponent at least 5^k-1
        for v in range(8):
            e=max(4,5**v-1)
            if (T+1)**e>B//X:break
            out[v]=e
        return out
    for b in goods(r,h):
        k=b+1;a=0
        if r%5==1:
            while k%5==0:a+=1;k//=5
        out[a]=min(out.get(a,b),b)
    return out

def filter_rows(h,rows):
    p,X,D=get(h);d={};ng=0;answer=[]
    for z,w,u in rows:
        assert z==5
        pp={5,w,u};rates=[fsup(r,h) for r in (w,u)];out=[]
        for a in goods(5,h):
            if a>sum(max(f,default=0) for f in rates):break
            if a==4:raise AssertionError
            s=(5**(a+1)-1)//4
            for j,c in rates[0].items():
                if j>a or a-j not in rates[1]:continue
                e=rates[1][a-j]; rs=[w or T+1,u or T+1]
                Z=X*5**a;R=D
                for r,b in zip(rs,[c,e]):
                    # truly unnamed label may belong to D; keep a separate max budget below.
                    if r!=T+1 and D%r:Z*=r**b
                    else:pass
                if Z*R>B:continue
                # Dedicated 398581 demand needed in addition to actual high-source powers.
                # Price each row's full power less the supply discount it actually receives; unknown label uses general weight4.
                total=X*5**a*p**(2*(h-1))*1093**2;den=p**2
                for r,v5,b in zip((w,u),(j,a-j),(c,e)):
                    if r==0:
                        # min of max(A/p^(2k),p^(2k)) for k: at least sqrt(A).
                        total*=(T+1)**(b//2)
                    else:
                        key=(r,v5,h)
                        if key not in d:
                            od=ords(r,p);vals=[]
                            for n in goods(r,h):
                                if (val((1,0),5,n+1) if r%5==1 else 0)!=v5:continue
                                vals.append(F(r**n,p**(2*val(od,p,n+1))))
                            d[key]=min(vals)
                        total*=d[key]
                if total>B*den:continue
                ok=True
                # Square-only flow to negative targets, and residues of forced output ending in forbidden squares
                for r,b in zip((w,u),(c,e)):
                    if r==0:continue
                    if r%3==2 and D%r:
                        other=u if r==w else w
                        if other and val(ords(5,r),r,a+1)+max((val(ords(other,r),r,x+1) for x in goods(other,h)),default=0)<b:ok=False
                if ok:out.append((a,j,a-j))
        if out:answer.append((z,w,u,out));ng+=int(w==0 or u==0)
    print('three-high five-inflow',h,len(answer),'generic',ng,'exp',Counter(a for z,w,u,os in answer for a,_,_ in os),'example',answer[:12],flush=True)
    # Every surviving row forces 5^6: minimum unknown high supply cannot change that.
    chain=[19531,127159831,7063513,7]
    R=wheel()[0] # all graph sources are explicit labels, never generic.
    assert (5**7-1)//4==chain[0] and all((x*x+x+1)%y==0 for x,y in zip(chain,chain[1:]))
    assert all(x in graph for x in chain[:-1]);assert all(all(ch%d for d in range(2,isqrt(ch)+1)) for ch in chain)
    for z,w,u,options in answer:
        assert all(a==6 for a,j,l in options) and not ({z,w,u}&set(chain))
    print('PASS no three extra high ordinary bases at h',h,flush=True)
    return answer
if __name__=='__main__':
    for h in (102,108):
        n,L=run(h);assert len(L)==n;filter_rows(h,L)
