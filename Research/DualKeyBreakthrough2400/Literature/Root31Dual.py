"""Disjoint priced flow: choose either true component or the new emissions at each named node; anonymous sources keep credit."""
from pathlib import Path
import sys,time,json
from math import prod,gcd,isqrt
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Forest import setup,sig,small_ban,Index,strip,val,V,fetch,B
from Root31Arithmetic import hs,HIST,prime
from collections import defaultdict
class Replay:
 def __init__(self,h,head,auth,d):
  self.h=h;self.head=head;self.X=31**2*331**h;self.A=3*sig(331,h);rt=fetch(HIST).get(str(h),{'roots':[3]})['roots'];self.nc=rt;self.Z=self.A//prod(p**val(self.A,p) for p in rt);assert gcd(self.Z,self.A//self.Z)==1
  nodes,ed=setup(h,auth);nodes.add(3);self.roots={r:val(self.A,r) for r in rt};self.children=defaultdict(list);self.d=d
  assert all(prime(r) for r in self.roots);self.nodes=nodes|set(rt);assert all(self.Z%p for p in self.nodes);self.ix=Index(self.nodes|{31,331});self.bad=7*11*19
  # Each labelled candidate has at most one parent and no directed cycle; remove all incoming edges at roots.
  for c,p in ed.items():
   if c in self.nodes and p in self.nodes and c not in self.roots:self.children[p].append(c)
  seen=set();todo=list(rt)
  while todo:
   p=todo.pop();assert p not in seen;seen.add(p);todo.extend(self.children[p])
  # Only reachable vertices can be active. Other labels need not be removed from residuals.
  self.ix=Index(seen|{31,331});self.mask=prod(seen)*31*331
 @cache
 def henselcap(self,p):
  # 331-adic depth of p^330-1, truncated at the entire available column; LTE for every (e+1).
  return 331**min(self.h-1,val(p**330-1,331))
 @cache
 def row(self,p,e):
  y=sig(p,e)//(2 if e%2 else 1);ch=[(c,val(y,c)) for c in self.children[p] if y%c==0];return y,self.ix.outside(y),ch
 @cache
 def node(self,p,c,mode):
  if mode==1:return min(self.node(p,c,3),self.node(p,c,2)) if p%4==1 and gcd(p+1,self.bad)==1 else self.node(p,c,3)
  sp=mode==2;e=c+((1-c)%4 if sp else c%2);best=B**(self.d or 1)+1;step=4 if sp else 2;ct=0
  def bare(e):
   if not self.d:return p**e
   a=p**((self.d-1)*e+c);den=2*31**2*self.henselcap(p)*(e+1)
   # Full ordinary/Euler output stripped only of fixed targets is covered at least once, including owned children whose incoming q^k is explicitly credited inside their node. Uniform monotone size-tail bound despite denominator e+1.
   return max(a,a*p**e//den)
  while ct<self.head and bare(e)<best:
   if any((e+1)%r==0 if p%r==1 else pow(p,e+1,r)==1 for r in (7,11,19)) or sig(p,e)%31**3==0:e+=step;continue
   ct+=1;y,out,kids=self.row(p,e);z=self.d
   if z==0:v=p**e*out
   else:
    # Charge full out, plus reserved fraction 1/z of all named row outputs landing inside named columns other than the children charged at their actual input.
    inn=y//out//(31**val(y,31)*331**val(y,331)*prod(t**a for t,a in kids))
    v=p**((z-1)*e+c)*out**z*inn
   cost=[self.node(c0,k,0) for c0,k in kids];v*=prod(cost)
   best=min(best,v)
   if mode==3:
    for (c0,k),w in zip(kids,cost):best=min(best,v//w*self.node(c0,k,1))
   e+=step
  return min(best,bare(e))
 def lower(self):
  c={p:self.node(p,a,0) for p,a in self.roots.items()};v=prod(c.values());v=min([v]+[v//c[p]*self.node(p,a,1) for p,a in self.roots.items()]);d=self.d or 1
  # X already paid in full; Z from fixed rows and nonsupport output from all labelled rows can coexist at Z primes (different real sources).
  z=(self.X*self.Z)**d*v
  if self.d:z*=max(1,isqrt(self.Z)//(2*31**2))
  return (len(str(z))-1)//d,z>B**d
if __name__=='__main__':
 h,hd,d=map(int,sys.argv[1:4]);assert __debug__ and d in (0,2,3,4,6);r=Replay(h,hd,'--discover' not in sys.argv,d);print(h,hd,d,r.lower(),flush=True)
