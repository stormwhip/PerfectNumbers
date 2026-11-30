"""Full 3-absent quadratic return for the canonical 7^906 key.
Reads only frozen arithmetic code under F/ and Lead/Color.py. Forest price is an explicit external lemma.
"""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Slit7 import *

def small(s,T,fast):
 Y=7**s;F=10**160;P=X*A*F;Q=2*Y-1;assert Q*Q*P>B
 live=bytearray([1])*T; pp=pow
 if fast:
  sys.path.insert(0,str(H.parents[1]/'UnifiedEvening2400/E/Deep3'));from FastMod import pp
  assert pp(2,(Q-1)//3,Q)==pow(2,(Q-1)//3,Q)
 for p in primes(100000):
  if p in (2,7):continue
  b=pow(2*Y,-1,p)
  if b<T:live[b::p]=bytes((T-1-b)//p+1)
 n=l=0
 for m in range(1,T,6):
  if not live[m] or gcd(m,133)>1:continue
  q=2*Y*m-1;n+=1
  for b in range(2,1000):
   u=pp(b,(q-1)//3,q)
   if u!=1:break
  else:raise ValueError(('subgroup',s,m))
  if (u*u+u+1)%q:continue
  l+=1
  for r in (u,q-u-1):
   if r>=5 and r%3==2 and r%3628==1 and A%r==0 and P*q*r<=B:raise ValueError(('live',s,m,r))
 return (n,l)

def high(s0,s1):
 # Independent h>=8 once q divides Phi3(r). Buy the basic t layer with the usual global cubic loss exactly once.
 d=dual();assert 3**5101>B and 7**5>5101
 for s in range(s0,s1+1):
  Q=2*7**s-1
  assert 7**(8*906+23*(906-s))*Q*(2*Q)**24*d.denominator>B**8*d.numerator*3**24*7**92,s
 print('PASS all h>=8, q|Phi3(r), positive cubic emitter,',s0,s1,flush=True)

def verify(c,s0,s1,credit=240,fast=False):
 n=0;extra=[];stat=[]
 for s in range(s0,s1+1):
  def one(qlo):return scan(s,inside=c!=0,forest=c!=0,premium=c!=0,mult=c,credit=credit,recip=c!=0,locate=c!=0,mlo=qlo)
  cnt,l,_=one(1);n+=cnt
  if l:
   assert c==1 and credit==240 and 491<=s<=504
   T=10
   while one(T)[1]:T*=10;assert T<=1000000
   a,b=small(s,T,fast);extra.append((s,T,a,b));print('split',extra[-1],flush=True)
 print('PASS',c,s0,s1,'windows',n,'secondary receipts',extra,flush=True)
 return extra
if __name__=='__main__':
 assert __debug__;p=argparse.ArgumentParser();p.add_argument('c',type=int,choices=[0,1,2]);p.add_argument('lo',type=int);p.add_argument('hi',type=int);p.add_argument('--credit',type=int,default=240,choices=[240,360]);p.add_argument('--openssl',action='store_true');v=p.parse_args();high(v.lo,v.hi);verify(v.c,v.lo,v.hi,v.credit,v.openssl)
