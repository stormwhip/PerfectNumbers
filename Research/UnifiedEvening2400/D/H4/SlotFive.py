"""Euler 5^1 and H=4 after one high b identified as 13 or 61; direct pair support test."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from ThreeTwo import P,T,F,B,X,prod,large
from collections import defaultdict
from math import gcd
# One positive square y at most; y=13 when b=61. Classify r and y by small bases or actual children of small negative squares.
bas=F(13,9)*F(6,5)*F(31,30)*F(3229,3228)*F((T+1)**2+T+2,(T+1)**2)**large
low=F(13,9)*F(6,5)*F(32,31)*F(183,169)
J=lambda x:F(x*x+x+1,x*x)
known={3,31,3229}; ban={7,11,19}; U=set(P)-{2,3,5}-known-ban
neg=[];us=U.copy()
for x in P:
 if x%3!=2 or x not in us or low*J(x)>2:continue
 n=x*x+x+1;ds=[]
 for p in P:
  if p*p>n:break
  if n%p==0:
   ds.append(p)
   while n%p==0:n//=p
 if n>1:ds.append(n)
 if set(ds)&ban:continue
 K=frozenset(ds)-known;neg.append((x,K,J(x)));U.update(K)
R=sorted([0]+[p for p in U if p!=13 and low*J(p)<=2]);Y=sorted([0]+[p for p in U if p%3==1 and not any((p*p+p+1)%t==0 for t in ban) and (p==13 or low*J(p)<=2)])
# 0 groups all values not in U; in ordinary positive-square role includes absence. Exact-negative support keyed by frozen sets.
def run():
 for b in (13,61):
  h=defaultdict(lambda:F(1));banned=[]
  for x,K,j in neg:
   if x!=b:h[K-{b}]*=j
  common=bas*F(b,b-1)*h[frozenset()]; Ry=[]
  def get(i):return h.get(frozenset({i}),F(1))
  def w(p):return F(p,p-1) if p else F(T+1,T)
  yvals=sorted([(w(y)*get(y),y) for y in (Y if b==13 else [13]) if y!=b],reverse=True)
  pair={}
  for K,j in h.items():
   if len(K)==2:
    i,k=K;pair[i,k]=j;pair[k,i]=j
  for r in R:
   if r==b:continue
   B0=common*w(r)*get(r)
   for wy,y in yvals:
    if y==r and y!=0:continue
    if B0*wy>=2:Ry.append((r,y))
    elif (r,y) in pair and B0*wy*pair[r,y]>=2:Ry.append((r,y))
  print('high b',b,'generic r count',sum(r==0 for r,y in Ry),'pair count',len(Ry),'r-values',len({r for r,y in Ry}), 'generic y count',sum(y==0 for r,y in Ry))
  print('generic r y', [y for r,y in Ry if r==0])
  yield b,Ry
if __name__=='__main__':list(run())
