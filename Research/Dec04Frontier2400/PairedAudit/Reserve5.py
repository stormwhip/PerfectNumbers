"""Independent 1/5 power-divisor reconstruction, exact-window norms and triangular divisibility."""
import sys,json,gzip
from pathlib import Path
from math import gcd,comb
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Reserve7 import root,lift,bound,R,P,S,A,C
from Verify import polygcd,integer_roots

def verify(n,s,r,l,h,c,cert):
 assert gcd(s,n)==gcd(r,s)==1 and 0<=l<=h and 0<r<s
 if cert=='direct':assert h-l<32 and all(n%(s*t+r)**c for t in range(l,h+1));return
 dim,u,polys=cert;assert 0<u<dim<=64 and 0<len(polys)<=dim;mid=(l+h)//2;radius=max(1,mid-l,h-mid);shift=(r*pow(s,-1,n)+mid)%n;low=s*l+r
 for poly in polys:
  assert len(poly)==dim and 0<sum(abs(a)*radius**j for j,a in enumerate(poly))<low**u;v=list(poly)
  for j in reversed(range(dim)):
   t=min(j,u);b=(u-t+c-1)//c;assert b*c+t>=u and (not b or (b-1)*c+t<u);scale=n**b;mult,rest=divmod(v[j],scale);assert not rest
   for k in range(t+1):v[j-t+k]-=mult*scale*comb(t,k)*shift**(t-k)
  assert not any(v)
 if any(not any(all(sum(a*pow(w,j,p) for j,a in enumerate(f))%p==0 for f in polys) for w in range(p)) for p in (2,3,5,7,11,13,17,19,23)):return
 g=[]
 for f in polys:g=polygcd(g,f)
 assert all(n%(r+s*(mid+x))**c for x in integer_roots(g,l-mid,h-mid))

def run(ell):
 z,bb={103:(C,26),269:(A,29)}[ell];book={(c,a,b,int(u)):w for e,c,a,b,u,w in json.loads(gzip.decompress((H.parent/f'HighBlocks/FullReserve5-{ell}.json.gz').read_bytes())) if e==ell};seen=set();cells=windows=direct=0
 for b in range(bb+1):
  for a in range(269):
   pp=P**a;ss=S**b;m=pp*ss;s=2*ell*m
   if m==1 or a*b and 10000*s**3>z:continue
   for c in (1,2):
    L=max(R,bound(m,8,c)+1);U=min(root(z//R,c),bound(m,5,c));
    if L>U:continue
    for x in lift(P,a):
     for y in lift(S,b):
      u=x+pp*((y-x)*pow(pp,-1,ss)%ss);u+=m*((1-u)*pow(m,-1,2*ell)%(2*ell));l=L+(u-L)%s
      if l>U:continue
      cells+=1;v=z*pow(u**c,-1,s)%s;v0=-(-z//U**c);v0+=(v-v0)%s;v1=z//l**c;cnt=(U-l)//s+1;inv=max(0,(v1-v0)//s+1)
      if min(cnt,inv)>300000:
       key=c,a,b,u;assert key not in seen;seen.add(key);start=(l-u)//s;end=(U-u)//s
       for t,cert in book[key]:assert start<=t<=end;verify(z,s,u,start,t,c,cert);start=t+1;windows+=1
       assert start==end+1
      elif cnt<=inv:direct+=cnt;assert all(z%p**c for p in range(l,U+1,s))
      else:
       direct+=inv
       for k in range(v0,v1+1,s):
        if not z%k:
         p=root(z//k,c);assert p**c*k!=z or p%s!=u or not l<=p<=U
 assert set(book)==seen;print('PASS reserve5',ell,cells,len(seen),windows,direct,flush=True)
if __name__=='__main__':
 for e in map(int,sys.argv[1:]):run(e)
