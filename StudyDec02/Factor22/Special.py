"""Emit exact alternate SNFS input polynomials (not a factorization)."""
import argparse
p=3349427;N,rem=divmod(p**23-1,(p-1)*461);assert not rem and pow(p,23,N)==1
ap=argparse.ArgumentParser();ap.add_argument('degree',choices=(3,4,6,8),type=int);d=ap.parse_args().degree;k=24//d;m=p**k
assert (m**d-p)%N==0 and (m**d-p)//N==p*(p-1)*461
# p is prime, hence x^d-p is Eisenstein at p; no repeated rational factor.
assert all(p%t for t in range(2,int(p**.5)+1))
print(f'n: {N}\nskew: {p**(1/d):.8f}\nc0: {-p}\nc{d}: 1\nY0: {-m}\nY1: 1')
