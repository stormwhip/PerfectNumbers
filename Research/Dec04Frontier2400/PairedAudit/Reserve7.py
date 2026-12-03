"""Independent high-return square scope for the proposed 1/7 ordinary internal reserve. Uses inherited 1/8 theorem."""
import sys,json,gzip
from pathlib import Path
from math import gcd,isqrt,prod
from functools import cache
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H),str(H.parents[1]/'CHGN2400')];from Verify import verify_window
P,S=31,3229;A=(P**269-1)//(30*S);C=(S**103-1)//3228;R=10**11+1
@cache
def root(x,d):
 if x<2 or d==1:return x
 if d==2:return isqrt(x)
 y=1<<((x.bit_length()+d-1)//d)
 while True:
  n=(y*(d-1)+x//(y**(d-1)))//d
  if n>=y:break
  y=n
 assert y**d<=x<(y+1)**d;return y
@cache
def lift(p,h):
 if not h:return (0,)
 if h==1:return tuple(x for x in range(1,p) if (x*x+x+1)%p==0)
 t=p**(h-1);res=tuple(x+t*((-(x*x+x+1)//t)*pow(2*x+1,-1,p)%p) for x in lift(p,h-1));assert len(res)==2 and all((x*x+x+1)%p**h==0 for x in res);return res
@cache
def bound(m,s,c):
 num=39*s;den=20*(2*s-c);g=gcd(num,den);return root(m**(num//g)-1,den//g)
def audit():
 packet={};seen=set();short=0;nc=0;wins=0
 for ell in (103,269):
  for e,c,a,b,r,ws in json.loads(gzip.decompress((H.parent/f'HighBlocks/FullReserve7-{ell}.json.gz').read_bytes())):
   key=e,c,a,b,int(r);assert ell==e and key not in packet;packet[key]=ws
 # Covers original b<=29(A),<=26(C), with deliberately relaxed shared bound for exact reproducibility.
 for a in range(269):
  for b in range(30):
   p=P**a;s=S**b;m=p*s
   if m<=10**54 or a*b and 10000*(206*m)**3>max(A,C):continue
   for c in (1,2):
    low=max(R,bound(m,8,c)+1);top=bound(m,7,c)
    for ell,n in ((269,A),(103,C)):
     end=min(top,root(n//R,c));M=2*ell*m
     if end<low:continue
     for x in lift(P,a):
      for y in lift(S,b):
       # Opposite-direction mixed radix. Add p at the first step, then m at the second.
       u=x+p*((y-x)*pow(p,-1,s)%s);u+=m*((1-u)*pow(m,-1,2*ell)%(2*ell));start=low+(u-low)%M
       if start>end:continue
       nc+=1;lens=[];axes=[]
       for k in range(c+1):
        if k==0:d,L,U=u,start,end
        else:d=n*pow(pow(u,k,M),-1,M)%M;L=-(-n//end**k);U=n//start**k
        L+=(d-L)%M;axes.append((k,L,U));lens.append(max(0,(U-L)//M+1))
       i=min(range(len(lens)),key=lens.__getitem__);cnt=lens[i];key=ell,c,a,b,u
       if cnt>500000:
        seen.add(key);j=(start-u)//M;last=(end-u)//M
        for hi,cert in packet[key]:assert j<=hi<=last and not verify_window(n,M,u,j,hi,cert);j=hi+1;wins+=1
        assert j==last+1
       else:
        short+=cnt;k,L,U=axes[i]
        for t in range(L,U+1,M):
         if k==0:assert n%t**c;continue
         if n%t==0:
          y=root(n//t,k);assert y**k*t!=n or y%M!=u or not start<=y<=end or n%y**c
 assert seen==set(packet);print('PASS independent reserve7',nc,len(seen),wins,short,flush=True)
if __name__=='__main__':audit()
