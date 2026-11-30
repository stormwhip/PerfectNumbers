"""Square-support lower bound on an anonymous external target pool: if R is the aggregate odd output supported off fixed and named and Euler is q-free, its real ordinary target product is a square divisible by R. Sieve the minimal multiplier, taking shared sources together rather than independently."""
from pathlib import Path
import sys,json
from functools import cache
from math import isqrt,gcd
sys.path.insert(0,str(Path(__file__).resolve().parent));from Support import *

def lower_square(Y,us):
 # For proof, a single nonresidue prime ell guarantees k>=2. A finite CRT sieve can instead certify a much larger uniform augmentation whenever external residue factors are ALL from known list. Conservative exact condition.
 if Y==1 or isqrt(Y)**2==Y:return 1
 for k in range(2,us+1):
  if isqrt(Y*k)**2==Y*k:return k
 return us+1
