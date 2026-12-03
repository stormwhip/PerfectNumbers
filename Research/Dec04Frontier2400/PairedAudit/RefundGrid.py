"""Far-K grid audit: exact one-Euler refund, opposite CRT construction and explicit row accounting."""
import json,sys
from pathlib import Path
from itertools import product
from math import prod,gcd
sys.path.insert(0,str(Path(__file__).resolve().parent));from OriginAxis import X,D,Y,H,P,S

def controls():
    for cs in product((1,3,11),repeat=3):
        for mask in range(8):
            options=[prod(cs)]+[prod(c for j,c in enumerate(cs) if i!=j) for i in range(3) if mask>>i&1]
            assert min(options)==prod(cs)//max([1,*[cs[i] for i in range(3) if mask>>i&1]])
    # A new expensive ambiguous satellite can absorb the refund, never decrease the lower product.
    assert min(3*11,3,11)==3 and min(3*11,11)==11

def run(K,quiet=False,positions=False,rebated=False):
    controls();A=(P**269-1)//(30*S);C=(S**103-1)//3228;V=X**40*D**5*Y**78*10**(40*K);rhs_full=H//(2**120 if rebated else 1);g=gcd(V,rhs_full);num,den=V//g,rhs_full//g
    # Beyond this bound even the upper estimate on the least representative cannot pass the price.
    cutoff=5*10**12+1
    while num*20002**40>=den*cutoff**38:cutoff*=2
    # q_ext<2m, q_int<=max(2m-1,5e12)+4ell*m <1078m once m>=cutoff, exp 35 <=40.
    whole=[];exts=[];loc={'A':[],'C':[]};anchors=[(61,1),(45,8),(40,10),(28,15),(16,20),(5,25),(1,27)]
    for i in range(269):
        m=P**i
        for j in range(102):
            if m>=cutoff:break
            ij=i,j;rhs=den*m**78;ext=num*max(10**8+1,2*m-1)**40>rhs
            if not ext and num*(2*m*10001-1)**40>rhs:
                ext=True
                first=(10**8+2+2*m-1)//(2*m);first+=int(first%2==0)
                lo,hi=0,10001;rem=rhs//num
                while hi-lo>1:
                    mid=(lo+hi)//2
                    if (2*m*mid-1)**40<=rem:lo=mid
                    else:hi=mid
                for k in range(first,lo+1,2):
                    q=2*m*k-1
                    if gcd(k,7*11*19*P*S)==1 and pow(2,q-1,q)==1:ext=False;break
            if ext:exts.append(ij)
            flags=[]
            for Z,ell,admissible in [(A,269,i==0 and j<=29),(C,103,i<=63 and j<=27 and (412*m)**7<=C**2 and not any(i>=a and j>=b for a,b in anchors))]:
                if not admissible:continue
                s=4*ell*m;r=(m*(2*pow(m,-1,4*ell)%(4*ell))-1)%s;floor=max(5*10**12,2*m-1)
                q=r+s*((floor-r+s-1)//s);assert q-s<floor<=q and (q+1)%m==0 and (q-1)%(4*ell)==0
                bad=num*q**35>rhs
                if not bad and (q+s*2000000>Z or num*(q+s*2000000)**35>rhs):
                    rem=rhs//num;left=q;right=q+s*2000000
                    while left+1<right:
                        mid=(left+right)//2
                        if mid**35<=rem:left=mid
                        else:right=mid
                    upper=min(left,Z);bad=not any(Z%v==0 for v in range(q,upper+1,s))
                flags.append(bad)
                if bad:loc['A' if Z==A else 'C'].append(ij)
            if ext and all(flags):whole.append(ij)
            m*=S
    z=dict(K=K,whole=whole,positive=sum(i*j>0 for i,j in whole),exterior=len(exts),internal={k:len(v) for k,v in loc.items()});
    if not quiet:print(json.dumps(z))
    if positions:return set(exts),{k:set(v) for k,v in loc.items()}
    return z
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 100)
