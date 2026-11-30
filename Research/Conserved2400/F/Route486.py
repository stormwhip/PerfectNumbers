"""Unique missing t unit in the exact (2,2) cell. No factoring, stdlib only."""
from math import gcd,isqrt
s=349667;t=1229048719;x=7**486;X=x*s*s*t*t;B=10**2400
sig=lambda p,h:(p**(h+1)-1)//(p-1)
S=sig(7,486)*sig(s,2)*sig(t,2);D=S//(s*t);P=2*s*t

def roots(o):return sorted({pow(3,(t-1)//o*k,t) for k in range(1,o) if gcd(k,o)==1})

def run():
 assert all(s%d and t%d for d in range(2,isqrt(s)+1)) and all(t%d for d in range(isqrt(s)+1,isqrt(t)+1))
 assert 2*3*41*487*10259==t-1 and all(pow(3,(t-1)//d,t)!=1 for d in (2,3,41,487,10259))
 assert all(all(p%d for d in range(2,isqrt(p)+1)) for p in (3,41,487,10259))
 assert gcd(D,7*s*t)==1 and 3**5100>B
 orders=[o for o in range(2,5101) if (t-1)%o==0 and o%4];assert orders==[2,3,6,41,82,123,246,487,974,1461,2922]
 # r=euler q => r == 2s-1 mod 4s. Nonfixed ordinary: r prime, and once reserved, remaining fixed capacities 1 at s,t each.
 # For primitive length o dividing true h+1, G_o= sigma(r^(o-1)) divides sigma(r^h). Need bound at 7: expose o in actual row.
 # 7-adic order of r is 1,2,3,6. No o divisible by 7. If positive valuation, 7^b | (r+1) or (r²±r+1).
 # Therefore odd(G_o) stripped of 7,s,t >= G_o / [2*s*t*(r²+r+1)]; no assumption about other primes in D.
 # X*r^(o-1)*stripped(odd(G_o)) | N; r doesn't divide own output. Thus X*r^(2*(o-1)-2) < 3 B s t as r²+r+1 <=(3/2)r² (r>=3).
 case={}
 for o in orders:
  rs=roots(o);assert len(rs)==sum(gcd(k,o)==1 for k in range(1,o));euler=sorted(r+t*((2*s-1-r)*pow(t,-1,4*s)%(4*s)) for r in rs);mb=euler[0]
  if o in [2,3,6,41]:case[o]=mb
  if o%2==0 and o>=82:assert X*mb**(2*(o-1)-2)>3*B*s*t
  if o%2==1 and o>=123:
   assert X*t**(2*(o-1)-2)>3*B*s*t
   for r in rs:
    if r<3 or r==7 or r%2==0 or X*r**(2*(o-1)-2)>3*B*s*t:continue
    if pow(2,r-1,r)!=1:continue
    g=sig(r,o-1); assert D%r and gcd(r,X)==1
    for target in (7,s,t,2):
     while g%target==0:g//=target
    assert X*D*r**(o-1)*g>B,(o,r)
 # o=41 fixed r labels cannot emit. True odd h+1 is odd multiple 41 => h=40 or h>=122.
 # t-cubic suppliers have no smaller possible odd prime base than this first Fermat survivor.
 for r0 in roots(3):
  for r in range(r0,7727631811,t):assert r%2==0 or pow(2,r-1,r)!=1
 lower=1327450273
 for r0 in roots(41):
  for r in range(r0,lower,t):assert r<3 or r%2==0 or pow(2,r-1,r)!=1
 assert lower>1e9 and X*lower**(2*122-2)>3*5101*B*s*t
 # For ordinary r^h all length uplift at 7 is <=h+1, basic part <=r²+r+1 hence 7^v <(3/2)r²*(h+1); for Euler one even factor as before.
 # With Euler q and 41|alpha+1, minimal alpha=81. Rule out all using same all-length estimate.
 assert X*case[41]**(2*81-2)>3*5101*B*s*t
 # If r^40 ordinary, Φ41 emits neither 7,3,13 (none are 41 and 41 not divisor of p−1).
 assert all((p-1)%41 for p in (7,3,13,s));assert t%41==1;print('PASS t residual routes: ordinary 3 or 41(h=40,r>=1327450273); Euler 2,3,6. Euler lower reps',case)
 return case
if __name__=='__main__':assert __debug__;run()
