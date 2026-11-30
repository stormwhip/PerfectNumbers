"""Independent exact abundance-only scan: no factoring, recurrence, or oracle."""
from math import prod,gcd
from fractions import Fraction
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'JointFrontier2400/Agents/D'));from Leaf import ROOT,FACT,T,prime,sig,state,B
# Only certified prime bases (Euler discount treated rationally exactly).
small=[p for p in range(3,100000,2) if prime(p)];q4=max(FACT[4]);r=ROOT[-2];q6=max(FACT[6]);t=T
known={1:[110,112,114,116,118,120,122,124],4:[33,37,38,21,24,25,28,29,30,32,34,36],6:[32,20,22,24,26,28,30],16:[65,69,74,76,77,84,90,92,94,97,98,101,104,105,106],22:[54,65,69,74,76,77,84,86,90,92,93,94,97,98,100],24:[54,65,69,74,76,77,84,86,90,92,93,94,97,98]}
def test(pk):
 raw=prod(sig(z,e) for z,e in pk);n=prod(z**e for z,e in pk);pool=set(small+ROOT+sum(FACT.values(),[]))-set(dict(pk));K=[p for p in pool if raw%p==0];assert all(prime(p) for p in K);ratio=Fraction(raw,n)*prod(Fraction(sig(z,2),z*z) for z in K);discount=min([Fraction(1)]+[Fraction(z*(z+1),sig(z,2)) for z in K if z%4==1 and all(not e%2 for _,e in pk)]);return ratio*discount>2
if __name__=='__main__':
 assert __debug__
 for f in known:
  p={1:2270377793,4:q4,6:q6,16:r,22:r,24:r}[f];P=[(7,34),(t,f)];u=state(P);assert u and u[1]%p==0;ex=[];h=0
  while p**(h+1)<=B:
   h+=1;pk=P+[(p,h)];st=state(pk);
   if st and h not in known[f] and test(pk):ex.append(h)
  print('OVER',f,ex,flush=True)
