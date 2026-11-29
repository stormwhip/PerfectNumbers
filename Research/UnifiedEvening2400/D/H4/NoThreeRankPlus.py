"""Sharper public no-3 theorem by rigorous majorant on uncharged large square rows and exact factor sets on all x<=K."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from CompleteSquares import all_outputs
from Stripped import K as PAID,A,C,X,B,possible,Q
from math import prod
from collections import defaultdict
T=200000;pset=all_outputs(T);fixed={31,3229};ban={3,7,11,19};J=lambda p:Q(p*p+p+1,p*p);U={};par=defaultdict(set);facs={};common=Q(31,30)*Q(3229,3228);K0=common
for x,ds in pset.items():
 if x in fixed|ban:continue
 if x%3==1:U[x]=Q(x,x-1);continue
 # assign highest nonfixed positive target arbitrarily. Negative high x assigned independent slot.
 U[-x]=Q(x,x-1)
 if ds&ban:continue
 subset=ds-fixed;facs[x]=subset
 if not subset:common*=J(x);U[-x]/=J(x)
 else:par[max(subset)].add(x)
for y,ss in par.items():U[y]=Q(y,y-1)*prod(J(x) for x in ss)
# proof that >=1 of H-1 slots outside all possible slot names. Full union of factors -- not just assigned maximum -- as hidden generic could be secondary target in exact test.
complete={abs(y) for y in U}|{y for ts in facs.values() for y in ts};assert all(possible(y,0)==1 and (y%4!=1 or possible(y,1)==1) for y in complete if y not in fixed)
# no prime overlap of mandatory A,C with paid small square claims here, because tail is priced with X only.
k=0
while X*(T+1)**(2*(k+1))<=B:k+=1
big=J(T+1)**k;anon=Q(T+1,T); weights=sorted([(w,y) for y,w in U.items()]+[(anon,0)]*24,reverse=True)
# Only the few smallest primes ever compete in endpoint branch. To avoid scanning the entire F list each time, every possible supported source must be pure-fixed or reach one of the chosen directed targets.
base_squares=[x for x,K in facs.items() if not K]
def exact(S):
 real=set(S);cands=set(base_squares)|set().union(*(par.get(y,set()) for y in real));return K0*big*prod(anon if y==0 else Q(abs(y),abs(y)-1) for y in S)*prod(J(x) for x in cands if -x not in real and facs[x]<=real)
def run(n):
 cnt=0;win=None
 def dfs(offset,S,room,price):
  nonlocal cnt,win
  if price>=2:
   u=exact(S+[0]);
   if u>=2:win=(S,float(u));return True
  if not room:return False
  for j in range(offset,len(weights)):
   if price*prod(w for w,y in weights[j:j+room])<2:break
   w,y=weights[j];t=price*w
   for z in S:
    if y<0 and -y in par.get(z,set()):t/=J(-y)
    if z<0 and -z in par.get(y,set()):t/=J(-z)
   cnt+=1
   if dfs(j+1,S+[y],room-1,t):return True
  return False
 r=dfs(0,[],n-1,common*big*anon);print(n,cnt,win,flush=True);return r
if __name__=='__main__':
 assert not run(15)
 assert run(16) # live relaxed countermodel; not an odd perfect number
