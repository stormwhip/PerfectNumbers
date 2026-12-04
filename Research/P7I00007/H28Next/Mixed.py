"""Independent pure P-supply bound and ordinary outgoing bounds at each i."""
from Engine import *
import Engine as E
from fractions import Fraction
from math import log10
window=load(H.parent/'Windows.json')['28'];U=Fraction(window['U_numerator'],window['U_denominator']);pi_orig=E.Q
@cache
def maybe_at(n,i):
 pi=P**i;a=2*pi-1
 if n<a:return False
 m=(-n)%pi;m+=pi*(((n-m)*pow(pi,-1,4))%4);m=m or 4*pi;top=n//a
 return m<=top and (m+4*pi<=top or n%m==0 and (n//m)%4==1)

def test(b,rows,roots,edges):
 assert all(pow(z,247,P)!=1 for z,e in rows);st=prepare(b,rows);V=set(roots)|{c for c,z in edges};assert all(pow(z,247,P)!=1 for z in V);pres,bad,F,X,S,D,_=st;ch={}
 for c,z in edges:ch.setdefault(z,[]).append(c)
 @cache
 def plain(z,lo):
  k=max(2,lo+lo%2);v=z**k;best=B+1
  while v<best:
   ns=s(z,k)
   if gcd(ns,prod(bad))==1 and all((S*ns)%(p**(e+1)) for p,e in F.items()):best=min(best,v*prod(plain(c,val(ns,c)) for c in ch.get(z,()) if ns%c==0))
   k+=2;v*=z*z
  return best
 M=prod(plain(z,val(D,z)) for z in roots);original=E.maybe;result=[];logs=[]
 try:
  for i in range(19,28):
   E.Q=2*P**i-1;E.maybe=lambda n:maybe_at(n,i);st2=prepare(b,rows);v=price(st2,roots,edges) if st2 else B+1;pure=X*M*E.Q*P**(12*(27-i))*U.denominator//U.numerator
   logs.append((i,len(str(pure))-1,len(str(v))-1));
   if max(pure,v)<=B:result.append(i)
 finally:E.Q=pi_orig;E.maybe=original
 return result,logs
