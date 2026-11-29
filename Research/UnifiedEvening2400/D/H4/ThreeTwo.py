"""Ranked overabundance test for 3^2 exactly; stdlib."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from NoThree import P,T,B,X,free,ban,large,F,prod
from collections import defaultdict
fixed={3,31,3229}; v=defaultdict(lambda:F(1)); parents=defaultdict(list); base=F(13,9)*F(31,30)*F(3229,3228)*F((T+1)**2+T+2,(T+1)**2)**large
# 13 forced, cannot be Euler; 5 absent except possibly as Euler.
assert F(13,9)*F(32,31)*F(183,169)*F(31,25)>2
for x in P:
 if x<=5 or x in fixed|ban or x>T:continue
 v[x]*=F(x,x-1)
 if x%3!=2:continue
 n=x*x+x+1;ds=[]
 for p in P:
  if p*p>n:break
  if n%p==0:
   ds.append(p)
   while n%p==0:n//=p
 if n>1:ds.append(n)
 if set(ds)&ban:continue
 rem=set(ds)-fixed
 if rem:v[max(rem)]*=F(x*x+x+1,x*x);parents[max(rem)].append(x)
 else:base*=F(x*x+x+1,x*x)
for y in list(v):
 if y>T:v[y]*=F(y,y-1)
# 13 present either high or ordinary exact square, already among the slots.
values=sorted([(val,y) for y,val in v.items() if y!=13]+[(F(T+1,T),0)]*8,reverse=True)
print('base',float(base),'13',float(v[13]),'head',[(y,round(float(z),5)) for z,y in values[:15]])
# 3^2, s,p fixed; 2 other high, 1 Euler, at most 2 positive squares -> 5 slots including 13
print('q!=5',float(base*v[13]*prod(val for val,y in values[:4])))
# 5 Euler no credit from 5 square and >=1 unit to 3 => at most 1 positive square. 5 plus 2 high plus 1 positive square; 13 cuts one of the remaining three.
print('q=5',float(base*v[13]*F(5,4)*prod(val for val,y in values[:2])))
# q=13 forces forbidden 7. Any unseen q has weight <= (T+1)/T.
top=lambda q,n:prod([z for z,y in values if y!=q][:n]); assert base*v[13]*F(T+1,T)*top(None,3)<2
qs=[q for w,q in values if q%4==1 and base*v[13]*w*top(q,3)>=2];assert sorted(qs)==[17,29,37,41,61]
# 17^a emits 9; therefore no remaining positive ordinary squares, so there
# are just two highs + Euler, and 13 is one of the highs.
assert base*v[13]*v[17]*top(17,1)<2
assert (29+1)%5==(37+1)%19==(41+1)%7==0
# q=61: besides 13 and 61, there are at most three further slots.
# The top 20 suffice; a set using even one later slot is too light.
from itertools import combinations
sub=[(z,y) for z,y in values if y!=61]; fac=base*v[13]*v[61]
assert fac*sub[0][0]*sub[1][0]*sub[20][0]<2 and fac*sub[0][0]*sub[1][0]<2
for comb in combinations(sub[:20],3):
 S={13,61}|{y for w,y in comb}; bound=fac*prod(w for w,y in comb)
 for y in S:
  for x in parents[y]:
   if x in S:bound/=F(x*x+x+1,x*x)
 assert bound<2
assert F(13,9)*F(32,31)*F(183,169)*F(3906,3125)>2
print('H=4, v3=2: only Euler 5^1 remains.')
