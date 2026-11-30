"""Generate optional rank n+1 or n-1 certificates; graph and verification never trust factor discovery."""
from pathlib import Path
from math import gcd,prod
from functools import cache
import sys,json,sympy as sp
H=Path(__file__).resolve().parent

def power(v,k,c,n):
 a,b=1,0;x,y=v
 while k:
  if k&1:a,b=(a*x+b*y*c)%n,(a*y+b*x)%n
  x,y=(x*x+y*y*c)%n,2*x*y%n;k//=2
 return a,b
book={}
@cache
def chain(z):
 if not sp.isprime(z):return False
 if z<2**64:return True
 for sign in (-1,1):
  fac=sp.factorint(z+sign,limit=100000);parts=[[int(a),int(h)] for a,h in fac.items() if sp.isprime(a) and chain(int(a))];F=prod(a**h for a,h in parts)
  if (F-1)**2<=z:continue
  out=[];c=next((c for c in range(2,200) if pow(c,(z-1)//2,z)==z-1),None)
  for a,h in parts:
   if sign==-1:w=next(w for w in range(2,1000) if pow(w,z-1,z)==1 and gcd(pow(w,(z-1)//a,z)-1,z)==1)
   else:
    for w in range(2,1000):
     den=(w*w-c)%z
     if gcd(den,z)>1:continue
     inv=pow(den,-1,z);v=((w*w+c)*inv%z,2*w*inv%z);x,y=power(v,(z+1)//a,c,z)
     if gcd(gcd(x-1,y),z)==1 and power(v,z+1,c,z)==(1,0):break
    else:raise ValueError(z)
   out.append([a,h,w])
  book[z]=[sign,c,out];return True
 return False
if __name__=='__main__':
 roots=[1404970415411272819358193261584178867119913529242866933468161530431];assert all(chain(r) for r in roots);print('certified',len(book),flush=True);(H/'Plus.json').write_text(json.dumps(book))
