"""Anonymous square completion: for genuine perfect N the ordinary outside is a square. Enclosures for its least square multiple via dyadic/small rational ratios, not radical assumptions."""
from pathlib import Path
import sys,json
from math import gcd,isqrt
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *

def kern(m,k):
 x=m
 for l in range(2,k+1):
  while x%(l*l)==0:x//=l*l
 return x
@cache
def lower_k(Y,qs=(3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103,107,109),limit=20000):
 # If Y*qfree divides a square, then square = Y*k. k can be tested by quadratic residue symbols mod many small odd primes even when Y not squarefree. If found actual square, exact k. Else certified k>limit.
 pp=[p for p in qs if gcd(Y,p)==1];a=bytearray(b'\x01')*(limit+1);a[0]=0
 for p in pp:
  b=Y%p;bad=[z for z in range(1,p) if pow(z*b,(p-1)//2,p)!=1]
  for z in bad:
   if z<=limit:a[z::p]=bytes((limit-z)//p+1)
 for j in range(1,limit+1):
  if a[j] and isqrt(Y*j)**2==Y*j:return j
 return limit+1

def forced_square_k(Y,rho=487):
 # If each prime dividing Y is 1 mod rho, Y nonsquare => its minimal square-completion cofactor (squarefree kernel, not a factorization) is a product of an odd-or-even positive number of such primes. Lower bound from direct exclusion of all primes r=1 mod rho dividing Y.
 assert gcd(Y,7*487)==1 and Y>1 and 7<=rho
 if isqrt(Y)**2==Y:return 1
 lim=10**9
 for a in range(1,lim//(2*rho)+1):
  r=2*rho*a+1
  if Y%r==0:return r
 return lim+1
