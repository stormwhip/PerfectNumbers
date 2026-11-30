"""Deterministic n±1 order certificate. Positive sign uses the norm-one group modulo each prime divisor."""
from pathlib import Path
from math import gcd
from functools import cache
import json
H=Path(__file__).resolve().parent
BIG=1404970415411272819358193261584178867119913529242866933468161530431
Z=503520251634863227

def mul(A,B,d,n):return ((A[0]*B[0]+d*A[1]*B[1])%n,(A[0]*B[1]+A[1]*B[0])%n)
def powpair(A,k,d,n):
 v=(1,0)
 while k:
  if k&1:v=mul(v,A,d,n)
  A=mul(A,A,d,n);k//=2
 return v

def checkplus(prime):
 book=json.loads((H/'Plus.json').read_bytes())
 @cache
 def test(n):
  if n==2:return True
  if n<2**64:return prime(n)
  sign,d,parts=book[str(n)];assert sign in (-1,1) and n%2 and gcd(n,2*d)==1;k=n+sign;F=1;seen=set()
  for l,h,w in parts:
   assert 2<=l<n and h>0 and test(l) and l not in seen;seen.add(l);F*=l**h
   if sign==-1:assert pow(w,k,n)==1 and gcd(pow(w,k//l,n)-1,n)==1
   else:
    den=w*w-d;assert gcd(den,n)==1;v=((w*w+d)*pow(den,-1,n)%n,2*w*pow(den,-1,n)%n);assert (v[0]**2-d*v[1]**2)%n==1 and powpair(v,k,d,n)==(1,0);x,y=powpair(v,k//l,d,n);assert gcd(gcd(x-1,y),n)==1
  assert k%F==0 and (F-1)**2>n;return True
 assert (Z**5-1)//(Z-1)==45751*BIG and test(BIG);return BIG
