"""Independent replay via two scalar lower bounds and one uniform Q floor.
Grid7 used only for (untrusted) prime/edge hints and archived prime certs.
"""
from pathlib import Path
import json,gzip,sys
from collections import defaultdict
from functools import cache
from math import gcd,prod
from VerifyFixed import sg,v
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'UnifiedEvening2400/TwoPivots'));from Verify import loadbook
B=10**2400;U=5336836487629459
i,j=map(int,(sys.argv[1] if len(sys.argv)>1 else '6,50').split(','));assert (i,j) in [(6,50),(44,24)];head=64 if i==6 else 128
p,s,t=7,349667,1229048719;fixed={p:486,s:i,t:j};X=prod(z**h for z,h in fixed.items());S=prod(sg(z,h) for z,h in fixed.items());caps={z:h-v(S,z) for z,h in fixed.items()};T=s**caps[s];M=p**caps[p]*t**caps[t]

def strip(y,base):
    while (g:=gcd(y,base))>1:y//=g
    return y

def main():
    grid=json.load(gzip.open(ROOT/'UnifiedEvening2400/TwoPivots/Grid7.json.gz'));_,prime=loadbook({'ecpp':grid['ecpp']})
    edges=set();vertices=set()
    for val in grid['cases'].values():
        if 'roots' in val:vertices.update(val['roots']);edges.update(map(tuple,val['owners']))
    if i==44:
        hint=json.load(gzip.open(Path(__file__).resolve().parent.parent/'B/Hints7.json.gz'));vertices.update(hint['verts']);edges.update(map(tuple,hint['edges']));_,prime=loadbook({'ecpp':{**grid['ecpp'],**hint['ecpp']}})
    for a,b in edges:vertices.update((a,b))
    vertices-=set(fixed)|{19};D=strip(S,p*s*t);roots=sorted(z for z in vertices if not D%z);active=roots[:];reach=set(roots);kids=defaultdict(list);potential=defaultdict(list)
    for a,b in sorted(edges):
        if a in vertices and b in vertices:potential[b].append(a)
    for z in active:
        for a in potential[z]:
            if a not in reach:active.append(a);reach.add(a);kids[z].append(a)
    assert all(prime(z) and (z%4!=1 or (z+1)%T) for z in reach)
    pool=p*s*t*prod(active)
    @cache
    def maxunit(z,l):
        for n in range(1,5101,2):
            if (l-1)%n or pow(z,n,l)!=1:continue
            k=0
            while n*l**(k+1)<=5100:k+=1
            if n>1:k+=v(z**n-1,l)
            return min(k,caps[l])
        return 0
    @cache
    def fee(z,h):
        f=h+(h%2);mmax=p**maxunit(z,p)*t**maxunit(z,t);best=B+1
        for _ in range(head):
            if z**f//mmax**2>=best:break
            y=sg(z,f);u,w=v(y,p),v(y,t)
            if y%19 and y%s and u<=caps[p] and w<=caps[t]:
                val=max(1,z**f//(p**u*t**w)**2)*prod(fee(a,v(y,a)) for a in kids[z] if y%a==0);best=min(val,best)
            f+=2
        return min(best,max(1,z**f//mmax**2))
    bonus=prod(fee(z,v(D,z)) for z in roots);K=(X*bonus)**10*M**19
    # Global, weaker m floor using Q>=T*m (no test-generator list/optimization).
    lo=1;hi=M+1
    while lo<hi:
        mid=(lo+hi)//2
        if K*(2*T*mid-1)**10>B**10*U*mid**19:lo=mid+1
        else:hi=mid
    Q=2*T*lo-1
    print('floor Q',len(str(Q))-1,'bonus',len(str(bonus))-1,flush=True)
    # A single q floor common to all 7,t depths. Split cyclotomic blocks;
    # QR excludes q on s (s=3 mod4) since q=-1 mod s.
    @cache
    def payable(z,f):
        ph={1:z-1};ans=1
        for n in range(2,f+2):
            if (f+1)%n:continue
            y=(z**n-1)//prod(c for d,c in ph.items() if n%d==0);ph[n]=y;y=strip(y,pool)
            if y<Q:ans*=y
        return ans
    @cache
    def ordinary(z,h):
        best=B+1;f=h+h%2
        for _ in range(head):
            if z**f>=best:break
            y=sg(z,f)
            if y%19 and all(v(y,l)<=cap for l,cap in caps.items()):
                val=z**f*payable(z,f)*prod(ordinary(a,v(y,a)) for a in kids[z] if y%a==0);best=min(val,best)
            f+=2
        return min(best,z**f)
    gen=prod(ordinary(z,v(D,z)) for z in roots);base=prod(payable(z,f) for z,f in fixed.items());print('weak',len(str(X*Q*gen*base))-1,'graph',len(active),flush=True)
    if X*Q*gen*base>B:
        print('PASS',i,j,'uniform cutoff, no CRT, reciprocity or depth partition required');return
    # Optional unused detailed test for comparison with the producer.
    # A fixed output block of p or t may also be reserved if q=-1 modulo its base.
    minimum=None;cnt=0;assert all(z%4==3 and f%2==0 for z,f in fixed.items())
    for w in range(caps[t]+1):
        for u in range(caps[p]+1):
            m=p**u*t**w
            if m<lo:continue
            qmin=2*T*m-1; mult=1;assert qmin>max(fixed.values())+1
            for z,f in fixed.items():
                if z==s or z==p and u or z==t and w:mult*=strip(sg(z,f),pool);continue
                # Reconstruct all possible q|untreated Phi_n(z) by positive cofactor CRT.
                phi={1:z-1}
                for n in range(2,f+2):
                    if (f+1)%n:continue
                    y=(z**n-1)//prod(c for d,c in phi.items() if n%d==0);phi[n]=y;y=strip(y,pool)
                    if y<qmin:mult*=y;continue
                    g=gcd(4*T*m,n)
                    if (qmin-1)%g:mult*=y;continue
                    step=4*T*m*(n//g);r=qmin+4*T*m*((1-qmin)//g*pow((4*T*m)//g,-1,n//g)%(n//g));c=y*pow(r,-1,step)%step or step
                    if r*c>y or r*(c+step)>y and y%c:mult*=y
            bound=X*qmin*gen*mult;assert bound>B,(u,w,len(str(bound))-1);cnt+=1;minimum=min(bound,minimum or bound)
    print('PASS',i,j,'all remaining exact depth pairs',cnt,'min integer floor',len(str(minimum))-1)
if __name__=='__main__':main()
