"""Exact pivot splits with subtree-local cuts, certified-factor tree and conserved raw emissions. Discovery/admission separate."""
import sys,json,time
from pathlib import Path
from functools import cache
from collections import defaultdict
from math import prod,gcd,isqrt
from fractions import Fraction as F
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Forest import B,W,R,Index,sig,val,strip,setup,fetch,af,small_ban
from Root31Arithmetic import HIST,prime
class Split:
 def __init__(self,h,head,auth,small):
  self.h=h;self.head=head;self.bad=7*11*19;self.nodes,ed=setup(h,auth);self.nodes.add(3);extra={3,5,13,17,23,29,37,41,43};self.nodes.update(extra);self.ed={c:p for c,p in ed.items() if c in self.nodes and p in self.nodes};self.ix=Index(self.nodes|{31,331});self.S0=3*331*sig(331,h);self.r=max(fetch(HIST).get(str(h),{'roots':[3]})['roots']);self.X0=31**2*331**h;self.small=small
  self.children=defaultdict(list)
  for c,p in self.ed.items():self.children[p].append(c)
  self.idx={p:i for i,p in enumerate(sorted(self.nodes))};self.rows={};self.donors={};self.proofs={}
 @cache
 def desc(self,p):return sum((1<<self.idx[c])|self.desc(c) for c in self.children[p])
 @cache
 def row(self,p,e):
  y=sig(p,e)//(2 if e%2 else 1);out=self.ix.outside(y);ch=[(c,val(y,c)) for c in self.children[p] if y%c==0];return y,out,ch
 @cache
 def node(self,p,c,mode,bad,mask,limited=()):
  # limited optional single fixed column residue capacities only for large exponents. No fictional equality if prefix returns less than capacity.
  if mode==1:return min(self.node(p,c,3,bad,mask,limited),self.node(p,c,2,bad,mask,limited)) if p%4==1 and gcd(p+1,bad)==1 else self.node(p,c,3,bad,mask,limited)
  sp=mode==2;e=c+((1-c)%4 if sp else c%2);best=B+1;step=4 if sp else 2;ct=0
  while ct<self.head and p**e<best:
   if any((e+1)%r==0 if p%r==1 else pow(p,e+1,r)==1 for r in small_ban(bad)) or sig(p,e)%31**3==0:e+=step;continue
   ct+=1;y,out,kids=self.row(p,e);v=p**e*out;cc=[(q,j,mask&self.desc(q)) for q,j in kids if not (mask>>self.idx[q])&1];cost=[self.node(q,j,0,bad,m,limited) for q,j,m in cc];v*=prod(cost);best=min(best,v)
   if mode==3:
    for (q,j,m),w in zip(cc,cost):best=min(best,v//w*self.node(q,j,1,bad,m,limited))
   e+=step
  return min(best,p**e)
 def inspect(self,P,S,X,lock):
  fixed={31:2,331:self.h}|dict(P)
  if gcd(S,self.bad)>1 or any(val(S,p)>e for p,e in fixed.items()):return None
  D=strip(S,prod(fixed));base=X*self.ix.outside(D)
  if X*D>B:return None
  roots={p:val(D,p) for p in self.ix.factors(D) if p in self.nodes};Ia=af(31,2)*af(331,self.h)*prod(af(p,e) for p,e in P);fr=Ia*prod(af(p,c+c%2) for p,c in roots.items());lo=fr if lock else min([fr]+[fr/af(p,c+c%2)*af(p,c+(1-c)%4) for p,c in roots.items() if p%4==1]);
  if lo>2:return None
  return (fixed,D,base,roots,Ia)
 def visit(self,s,lock,extra=(),absent=()):
  fixed,D,base,root,Ia=s
  if set(absent)&root.keys():return B+1
  roots=root|{p:1 for p in extra if p not in root};fr=Ia*prod(af(p,c+c%2) for p,c in roots.items());lo=fr if lock else min([fr]+[fr/af(p,c+c%2)*af(p,c+(1-c)%4) for p,c in roots.items() if p%4==1]);
  if lo>2:return B+1
  bad=self.bad*prod(set(absent)|{p for p in (5,13,17,23,29) if p not in roots|fixed and lo*af(p,1)>2});bad=prod(set(small_ban(bad)));cut=sum(1<<self.idx[p] for p in set(roots)|{p for p in fixed if p in self.idx});cs={p:self.node(p,c,0,bad,cut&self.desc(p)) for p,c in roots.items()};v=base*prod(cs.values());return min([v]+([] if lock else [v//cs[p]*self.node(p,c,1,bad,cut&self.desc(p)) for p,c in roots.items()]))
 def evaluate(self,s,lock):
  v=self.visit(s,lock)
  if v>B or self.small==0:return v
  # Full coverage, branch absence/presence; handle fixed primes and already forced by removing from the candidate mask.
  from itertools import product
  pp=[p for p in (5,13,17,23,29)[:self.small] if p not in s[0] and p not in s[3]];return max(v,min(self.visit(s,lock,[p for p,z in zip(pp,m) if z],[p for p,z in zip(pp,m) if not z]) for m in product((0,1),repeat=len(pp))))
 def split(self,p,X,S,lock,fixed):
  D=strip(S,prod(fixed));assert D%p==0 and p not in fixed;c=val(D,p);core=X*partall(D,p);fs=[]
  for sp in range(1+int(not lock and p%4==1)):
   if sp and gcd(p+1,self.bad)>1:continue
   step=4 if sp else 2;f=c+((1-c)%4 if sp else c%2)
   while core*p**f<=B:
    y=sig(p,f)//(1+sp)
    if gcd(y,self.bad)==1:fs.append((f,X*p**f,S*y,lock or sp))
    f+=step
  return fs
def partall(n,p):return n//p**val(n,p)
def go(h,hd,auth,small,deep=0):
 s=Split(h,hd,auth,small);r=s.r;rr={};t=time.time();base={31:2,331:h};fs=s.split(r,s.X0,s.S0,0,base);print('start',h,r,len(fs),flush=True)
 for f,X,S,lock in fs:
  P=[(r,f)];a=s.inspect(P,S,X,lock)
  if a is None:continue
  v=s.evaluate(a,lock)
  if v<=B and deep and (set(a[3])-{3}):
   # split on the largest authenticated compelled donor, across ALL admissible exponents; no truncation except strict input tail.
   q=max(set(a[3])-{3});sv=B+1;children={}
   for e,X2,S2,lock2 in s.split(q,X,S,lock,a[0]):
    b=s.inspect(P+[(q,e)],S2,X2,lock2)
    if b is not None:w=s.evaluate(b,lock2);sv=min(sv,w)
    else:w=B+1
    if w<=B:children[e]=len(str(w))-1
   v=max(sv,v);print(' f',f,'q',q,'subremain',len(children), 'floor',len(str(v))-1,flush=True)
  if v<=B:rr[f]=len(str(v))-1
 print(h,'open',len(rr),'min',min(rr.values(),default=2400),'map',rr,'sec',time.time()-t,flush=True);return rr
if __name__=='__main__':
 assert __debug__;h,hd,sm,dep=map(int,sys.argv[1:5]);print(go(h,hd,'--discover' not in sys.argv,sm,dep))
