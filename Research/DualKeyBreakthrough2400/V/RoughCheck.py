"""Wheel of 25 small primes only, no primality sieve above 97. Test gcd via batches of surviving integers."""
from math import gcd,isqrt,prod
from sys import argv
from time import perf_counter
W=[j for j in range(2,98) if all(j%k for k in range(2,isqrt(j)+1))]; A=(31**269-1)//(30*3229);C=(3229**103-1)//3228

def check(z,l,limit):
 assert gcd(prod(W)*l,z)==1
 step=2*l;size=(limit-1)//step;N=10**6;hit=0
 for start in range(1,size+1,N):
  n=min(N,size-start+1);ar=bytearray([1])*n;base=1+start*step
  for d in W:
   if step%d:
    # Find first erased residue directly using finite search of <=97 integers.
    a=next(j for j in range(d) if (base+step*j)%d==0);ar[a::d]=bytes((n-1-a)//d+1)
  i=ar.find(1);acc=1;nacc=0
  while i>=0:
   acc*=base+i*step;nacc+=1;hit+=1
   if nacc==24:assert gcd(acc,z)==1;acc=1;nacc=0
   i=ar.find(1,i+1)
  assert gcd(acc,z)==1
 print('rough through',limit,'index',l,'wheel survivors incl composites',hit,flush=True)
if __name__=='__main__':
 assert __debug__
 for z,l,n in ((A,269,int(argv[1])),(C,103,int(argv[-1]))):check(z,l,n)
