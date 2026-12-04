"""Independent bottom-up h46 closure replay; no arithmetic routine from Verify.py or Joint."""
from pathlib import Path
from hashlib import sha256
from math import prod,gcd
import json,sys
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'ProofTreeV22'));from BigPrime import prime64,certify_ecpp

def run():
 assert __debug__
 P=(7**19-1)//(6*419);assert prime64(P) and 419*P==sum(7**i for i in range(19))
 T,W=48658061674967,1292257026677746499683;A=1;power=1
 for _ in range(46):power*=P;A+=power
 A,rem=divmod(A,T*W);assert not rem and gcd(A,2*7*419*T*W*P)==1
 bk=json.loads((H/'Growth.json').read_bytes());reg=json.loads((R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json').read_bytes())['ecpp'];reg.update(json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']);roots={419,T,W};owners={};children={}
 for p,z in bk['edges']:
  assert p not in roots and p not in owners;owners[p]=z;children.setdefault(z,[]).append(p)
 allz=roots|set(owners);unpaid=set(allz)
 for z in sorted(unpaid):
  stack=[z];seen=set()
  while stack:
   p=stack.pop()
   if p in seen:continue
   if p<2**64:assert prime64(p)
   elif str(p) in reg:assert certify_ecpp(p,reg[str(p)])
   else:
    rows=bk['pock'][str(p)];fac={q:e for q,e,a in rows};assert len(fac)==len(rows) and all(e>0 and 1<q<p for q,e in fac.items());F=prod(q**e for q,e in fac.items());assert F**2>p and (p-1)%F==0
    for q,e,a in rows:assert pow(a,p-1,p)==1 and gcd(p,pow(a,(p-1)//q,p)-1)==1;stack.append(q)
   seen.add(p)
  cert=z;vis=set()
  while cert not in roots:
   assert cert not in vis;vis.add(cert);cert=owners[cert]
  assert 2<z<2*P**39-1 and z not in (7,19,P) and A%z
 # Node-by-node cap equivalent to a monotone cutoff. All successful tests
 # price only exact rows with sigma<Q. No P-supply or other-donor lemma needed.
 assert all(z<2*P**37-1 for z in allz) and sum(7**j for j in range(19))*13*31>2*7**18*9*25
 for i,ban in ((39,19),(37,57),(37,95)):
  Q=2*P**i-1;CAP=10**350;divisors=[2,7,P,A,*allz];M={};MAX=0;unpaid=set(allz)
  while unpaid:
   ready=[z for z in unpaid if all(c in M for c in children.get(z,[]))];assert ready
   for z in ready:
    best=CAP;v=z*z;s=v+z+1
    while v<CAP:
     if gcd(s,ban)==1 and v<best:
      assert s<Q;outs=s
      for d in divisors:
       while (a:=gcd(outs,d))>1:outs//=a
      p=v*outs
      for c in children.get(z,[]):
       if s%c==0:p*=M[c]
      best=min(best,p);MAX=max(MAX,s)
     s=s*z*z+z+1;v*=z*z
    M[z]=best;unpaid.remove(z)
  product=prod(M[z] for z in roots);lower=7**18*P**46*A*Q*product
  assert lower>10**2400;exp=len(str(lower))-1
  assert len(allz)==583
  print('Cold h46: i',i,'ban',ban,'log10 lower floor',exp,'max priced sigma digits',len(str(MAX)), 'roots',[(z,len(str(M[z]))) for z in sorted(roots)])
if __name__=='__main__':run()
