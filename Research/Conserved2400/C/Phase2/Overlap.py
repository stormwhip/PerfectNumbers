"""Virtual debit between certified ordinary tariff supply and anonymously compelled demand using the 487-class quadratic restriction. Joint cost bound for A if q∤A; see Eq. in documentation."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Tariff import *
A=(7**487-1)//(6*s*t)

def symmetric_hits(c,d):
 # Testing the inner CRT range up to lambda*M (not general y^tau>2) strictly raises per-A-row low-order premium: r≥lambda*p^i*t^j except the few outside-A examples. All r|A satisfy r=1 mod974.
 L=10**5;joint=[]
 for j,(n,ys) in enumerate(cubic(t,d)):
  inv=1
  for i,(m,rs) in enumerate(cubic(p,c)):
   K=m*n
   for a in rs:
    for b in ys:
     x=a+m*(((b-a)*inv)%n);x+=K*(((1-x)*pow(K,-1,974))%974)
     if x<3:x+=974*K
     for r in range(x,min(A,L*K)+1,974*K):
      if A%r==0:joint.append((i,j,r))
   inv=(inv*pow(p,-1,n))%n
 return joint
if __name__=='__main__':print(symmetric_hits(486,53))
