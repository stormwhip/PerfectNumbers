"""Verify the compact h=22 disjoint ordinary forest and exact survivor set."""
import json, sys, runpy
from pathlib import Path
from math import prod,gcd,log10
from functools import cache
from fractions import Fraction
H=Path(__file__).resolve().parent; R=H.parents[1];sys.path.insert(0,str(R/'ProofTreeV22'))
from BigPrime import prime64,certify_ecpp

def main():
 assert __debug__
 def load(p):return json.loads(p.read_bytes())
 W=runpy.run_path(str(H.parent/'Windows.py')); windows=W['calculate']()['22'];assert windows==load(H.parent/'Windows.json')['22'];P=W['P'];B=W['B'];U=Fraction(windows['U_numerator'],windows['U_denominator']);X=7**18*P**22
 roots=(419,47,15227,134310838217021549640231207000497);T=(7**19-1)//6*((P**23-1)//(P-1));assert T%prod(roots)==0
 pkt=load(H/'Packet.json');pock=load(H.parent/'Forest/Grown.json')['pock']|pkt['pock']; chains=load(R/'Dec04Frontier2400/LowKeys/Registry.json')['ecpp']|load(R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json')['ecpp']
 @cache
 def prime(n):
  if n<2**64:return prime64(n)
  if str(n) in chains:return certify_ecpp(n,chains[str(n)])
  rows=pock[str(n)];F=1;seen=set()
  for q,e,a in rows:
   assert 1<q<n and q not in seen and e>=1 and prime(q);seen.add(q);F*=q**e
   assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
  return F**2>n and (n-1)%F==0
 children={};nodes=set(roots)
 for c,z in pkt['edges']:
  assert c not in nodes;nodes.add(c);children.setdefault(z,[]).append(c)
 assert all(prime(z) and z not in (2,7,19,P) and z<2*P**8-1 and pow(z,247,P)!=1 for z in nodes)
 seen=set();cap=10**215
 def cost(z):
  assert z not in seen;seen.add(z);kids={c:cost(c) for c in children.get(z,[])};best=cap;k=2
  while z**k<best:
   s=(z**(k+1)-1)//(z-1)
   if s%19:best=min(best,z**k*prod(v for c,v in kids.items() if s%c==0))
   k+=2
  return best
 masses=[cost(z) for z in roots];assert seen==nodes;M=prod(masses);print('nodes',len(nodes),'subtree logs',[round(log10(m),6) for m in masses], 'total log',round(log10(M),6));surv=[]
 for i,alphas in windows['windows'].items():
  i=int(i);assert i>=8;Q=2*P**i-1;c=21-i
  for alpha in alphas:
   if X*M*Q**alpha*P**(12*c)*U.denominator<=B*U.numerator:surv.append((i,alpha))
 assert surv==[(i,1) for i in range(11,22)];print('survivors',surv)
if __name__=='__main__':main()
