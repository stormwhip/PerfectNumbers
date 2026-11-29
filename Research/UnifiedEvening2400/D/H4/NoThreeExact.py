"""Sharp 3-free slot count with exact square target subsets and source/target conflict correction."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from NoThree import *
# Values sorted coarse bound; perform exact refunds for negative chosen slots.
parents={}; from collections import defaultdict
par=defaultdict(list)
for x in P:
 if x%3!=2 or x<=3 or x in free|ban or x>T:continue
 n=x*x+x+1;ds=[]
 for p in P:
  if p*p>n:break
  if n%p==0:
   ds.append(p)
   while n%p==0:n//=p
 if n>1:ds.append(n)
 if set(ds)&ban:continue
 rem=set(ds)-free
 if rem:par[max(rem)].append(x)
# Geometric rank-weights overestimate; select exact set only in its inexpensive prefix.

def exact(selected):
 z=F(31,30)*F(3229,3228)*F((T+1)**2+T+2,(T+1)**2)**large
 real=set(selected);z*=prod(F(abs(y),abs(y)-1) if y else F(T+1,T) for y in selected)
 for x,ds in support.items():
  if -x not in real and ds<=real:z*=F(x*x+x+1,x*x)
 return z
support={}
for x in P:
 if x<=3 or x%3!=2 or x in free|ban:continue
 s=x*x+x+1;ds=set()
 for p in P:
  if p*p>s:break
  if s%p==0:
   ds.add(p)
   while s%p==0:s//=p
 if s>1:ds.add(s)
 if not ds&ban:support[x]=ds-free

def solve(n):
 rows=sorted(values+[(F(T+1,T),0)]*max(0,n-9),reverse=True);count=0; witness=[]
 def pick(j,S,left,price):
  nonlocal count
  if price>=2 and exact(S)>=2:witness.append((tuple(S),exact(S)));return True
  if not left:return False
  for i in range(j,len(rows)):
   if price*prod(w for w,y in rows[i:i+left])<2:break
   w,y=rows[i];p=price*w
   for z in S:
    if y<0 and -y in par.get(z,[]):p/=F(y*y-y+1,y*y)
    if z<0 and -z in par.get(y,[]):p/=F(z*z-z+1,z*z)
   count+=1
   if pick(i+1,S+[y],left-1,p):return True
  return False
 result=pick(0,[],n,base);print(n,count,result,[(s,float(x)) for s,x in witness]);return result
if __name__=='__main__':
 for n in range(9,16):
  if solve(n):break
