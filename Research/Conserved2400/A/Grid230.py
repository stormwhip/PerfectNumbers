"""Pointwise independent ancestor bounds plus split-column dual. 7:486 exact cell (2,30), mask9."""
from pathlib import Path
import sys,json
from functools import cache
from math import prod
from fractions import Fraction as F
H=Path(__file__).resolve().parent;P2=H.parent/'C'/'Phase2';sys.path.insert(0,str(P2));import DualOptimize as D
from Indiv import strip_block,sig,V,B

def calc(mask=9,w=None,extra=(),head=80,mode='spec23',rounds=0,verbose=True,small=()):
 D.SM=(*D.SM[:4],*small)
 if mode.startswith('brac'):
  from EmitGraph import emitgraph
  D.graphmode=lambda n:emitgraph(int(n[4:]),'brace')
 m=D.Model('2,30',mode,mask,extra,head=head);st=m.st;k=8
 if not m.valid:return B**8+1,{}
 if w is None:w={}
 w={int(p):a for p,a in w.items() if int(p) in m.labels};A=F(m.A,m.D);bud=B**k+1
 @cache
 def I(p,f):return F(sig(p,f),p**f)
 def solve(w):
  groups={a:prod(p for p in w if w[p]==a) for a in set(w.values())}
  @cache
  def tax(y):return prod((y//strip_block(y,p))**a for a,p in groups.items())
  @cache
  def node(z,h,prior,depth):
   f=h+h%2;best=bud;pw=k-w.get(z,0);rest=prior/I(z,f);path=None
   for _ in range(head):
    c=z**(f*pw)
    if c>=best:break
    row=m.row(z,f)
    if row:
     y,ch,out=row;ab=rest*I(z,f)*prod(I(p,h0+h0%2) for p,h0 in ch)
     if ab<=2:
      pr=F(ab.numerator*10**8//ab.denominator,10**8) if depth>=1 else ab
      c*=out**k*tax(y)
      if c<best:
       for p,h0 in ch:
        c*=node(p,h0,pr,depth+1)[0]
        if c>=best:break
      if c<best:best=c;path=(f,y,ch,pr)
    f+=2
   if z**(f*pw)<best:best=z**(f*pw);path=(f,1,(),None)
   return best,path
  X=st.X*prod(strip_block(sig(p,h),m.pool) for p,h in st.rows.items());val=X**k*tax(st.S)*prod(node(z,h,A,0)[0] for z,h in m.h0.items());sp={};incoming=st.S
  def walk(z,h,pr,dep):
   nonlocal incoming
   f,y,ch,p2=node(z,h,pr,dep)[1];sp[z]=f;incoming*=y
   for p,h0 in ch:walk(p,h0,p2,dep+1)
  if val<=B**k:
   for z,h in m.h0.items():walk(z,h,A,0)
  return val,{z:V(incoming,z)-sp.get(z,0) for z in m.labels if incoming%z==0 or z in sp}
 best=0;bw={}
 for it in range(max(1,rounds)):
  v,d=solve(w)
  if v>best:best=v;bw=w.copy();print('grid230',extra,it,(len(str(v))-1)//8,flush=True) if verbose else None
  if v>B**8 or not rounds:break
  rank=sorted(d,key=lambda p:abs(d[p])*p.bit_length(),reverse=True);amt=2 if it<15 else 1
  for p in rank[:(28 if it%7 else 100)]:
   x=max(0,min(7,w.get(p,0)+(amt if d[p]>0 else -amt if d[p]<0 else 0)))
   if x:w[p]=x
   else:w.pop(p,None)
 return best,bw
if __name__=='__main__':
 sys.set_int_max_str_digits(0);calc(rounds=int(sys.argv[1]) if len(sys.argv)>1 else 1)
