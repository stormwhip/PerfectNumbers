"""Generic H counting theorem on the finite priced square source universe. Cheap maximum-likelihood witness not claimed as an OPN."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from NoThreeExact import *
from Stripped import possible

def solve(n):
 # For a 3-free solution with H-1 slots, if all explicitly chosen slots miss A in allowed exponents AND all bases share no A, odd negative t may not be a square target.
 # CAUTION: negative square outputs yield only positives, as used in H3. Works also without 3, so at least one nongeneric fixed slot cannot be required -- actually >=1 GENERIC slot required.
 U={abs(y) for _,y in values if y};assert all(possible(p,0)==1 and (p%4!=1 or possible(p,1)==1) for p in U if p not in free)
 cap=F(T+1,T);rows=[x for x in values if x[1]!=0]+[(cap,0)]*n;rows.sort(reverse=True)
 maxreal=n-1;nodes=0;wins=[]
 def dfs(i,S,left,price):
  nonlocal nodes
  if price>=2:
   val=exact(S+[0]);
   if val>=2:wins.append((S,float(val)));return True
  if not left:return False
  for j in range(i,len(rows)):
   if price*prod(w for w,x in rows[j:j+left])<2:break
   w,y=rows[j];p=price*w
   for z in S:
    if y<0 and -y in par.get(z,[]):p/=F(y*y-y+1,y*y)
    if z<0 and -z in par.get(y,[]):p/=F(z*z-z+1,z*z)
   nodes+=1
   if dfs(j+1,S+[y],left-1,p):return True
  return False
 res=dfs(0,[],maxreal,base*cap);print(n,res,nodes,wins[:1]);return res
if __name__=='__main__':
 for n in range(13,18):
  if solve(n):break
