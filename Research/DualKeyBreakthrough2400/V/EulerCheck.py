"""Independent verifier of specified excluded (cell,alpha) on frozen certified 39/20 losses only."""
from pathlib import Path
from math import gcd,isqrt
import json,sys
here=Path(__file__).resolve().parent;old=here.parents[1]/'Conserved2400'/'D';sys.path.insert(0,str(old));from Summary import banks
s=3229;x=31**268*s**102;y=x//s;A=(31**269-1)//30//s;C=(s**103-1)//(s-1);D=A*C;B=10**2400
P=[z for z in range(3,2000,2) if all(z%d for d in range(2,isqrt(z)+1))]
def run():
 tab=json.loads((here.parent/'Literature/Euler.json').read_bytes())['remaining_by_exact_alpha'];dom=set(map(tuple,json.loads((old/'Reserved.json').read_bytes())['remain']));gs=banks(39,20);remaining={}; cnt=0
 if '--rebate' in sys.argv:
  from fractions import Fraction
  tab=json.loads((here.parent/'B/Rebate.json').read_bytes())['remaining_by_exact_alpha'];targets={14716545665249:138902479,325315045204823183:104638903};assert len(set(targets.values()))==2 and not set(targets)&set(targets.values())
  for r,t in targets.items():
   assert (r*r+r+1)%t==0 and all(t%j for j in range(2,isqrt(t)+1)) and t%31!=30 and gcd(t,x*D)==1 and t>10**8 and all(t not in bank for bank in gs)
   deficit=max(Fraction((31**u*s**v)**39,r**40) for u,v in gs[0][r]);h=2;atom=t*t
   while atom*x<=B:
    z=(atom*t-1)//(t-1);money=1
    for p0 in (31,s):
     while z%p0==0:z//=p0;money*=p0
    assert Fraction(atom**20,money**39)>=deficit;atom*=t*t;h+=2
   del gs[0][r]
 for i,j in dom:
  m=31**i*s**j;loss=0
  for bank in gs:
   for by_uv in bank.values():loss+=max([0]+[k for (u,v),k in by_uv.items() if u+i<=268 and v+j<=101]);
  lim=(B**20<<((loss+15)//16))//(x**20*(y//m)**39)
  for a in (5,9,13,17,21,25):
   claimed=(i,j) not in set(map(tuple,tab[str(a)]));n=1
   while n<10000:
    q=m*2*n-1;H=10**42 if q>10**8 else 10**18
    if max(A*q**(20*a),D*q**(19*a))*H**20>lim:break
    assert q>2000
    if D%q and D*q**(20*a)*H**20>lim:n+=2;continue
    if gcd(n,31*s*7*11*19)==1 and all(q%p for p in P) and pow(2,q-1,q)==1 and all((q**(a+1)-1)//(q-1)%p for p in (7,11,19)):break
    n+=2
   if n>=10000:
    q=2*n*m-1;assert q>10**8 and D*q**(20*a)*10**840>lim
    lo=n;hi=n*2
    def beyond(jj):
     v=2*m*jj-1;return max(A*v**(20*a),D*v**(19*a))*10**840>lim
    while not beyond(hi):hi*=2
    while hi-lo>1:
     mid=(lo+hi)//2
     if beyond(mid):hi=mid
     else:lo=mid
    assert hi-n<10**8
    excluded=all(D%(2*m*j0-1) for j0 in range(n,hi,2))
   else:excluded=max(A*q**(20*a),D*q**(19*a))*H**20>lim
   assert claimed==excluded,(i,j,a,n);cnt+=int(excluded)
   if not excluded:remaining.setdefault(a,set()).add((i,j))
 print('conditional exact-alpha rejects',cnt,'retained',[len(remaining.get(a,())) for a in (5,9,13,17,21,25)],'all-high new',sorted(dom-set.union(*remaining.values())))
if __name__=='__main__':assert __debug__;run()
