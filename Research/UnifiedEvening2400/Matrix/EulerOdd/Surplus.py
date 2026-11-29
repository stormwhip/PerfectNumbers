"""Extend the Euler fixed price: compulsory small rows with excess (not a second copy of paid mass)."""
from pathlib import Path
import argparse,json,sys
from functools import cache
from fractions import Fraction
from math import isqrt,prod
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Check import P,load
B=P.B

def prime_sieve(n):
 tab=bytearray(b'\1')*(n+1);tab[:2]=b'\0\0'
 for p in range(2,isqrt(n)+1):
  if tab[p]:tab[p*p::p]=bytes((n-p*p)//p+1)
 return tuple(i for i,z in enumerate(tab) if z)
SMALL=prime_sieve(100000)
@cache
def level(t,r,orderlist):
 if r%t==1:return 1,0
 for o in orderlist:
  if pow(r,o,t)==1:
   j=1
   while pow(r,o,t**(j+1))==1:j+=1
   return o,j
 return None,0

def price(p,e,t,f,w,orders,L,known=()):
 X=p**e*t**f;A=P.G(p,e);S=A*P.G(t,f);a=P.vp(A,t);b=P.vp(S,p);D=S//(2*p**b*t**a);assert P.vp(S,2)==1 and P.vp(S,t)==a
 d=f-a;F=P.correction(L,t,w,d);coins={};Z=D; ban=P.ORDER[:P.ORDER.index(p)]
 for r in tuple(dict.fromkeys((*known,*SMALL))):
  if Z%r==0:
   c=P.vp(Z,r);Z//=r**c;coins[r]=c
  if Z==1:break
 gamma=Fraction(1);impossible=False;rec=[]
 for r,c in coins.items():
  assert r not in (t,p) and r not in ban;o,j=level(t,r,tuple(orders));base=Fraction(1);lowest=None;h=c+c%2;powr=r**h;rpow=r**c;cap=B*rpow//(X*D);big=t**(w*d)
  while powr<=cap:
   if lowest and powr*lowest.denominator>=big*lowest.numerator:break
   n=h+1; v=0 if o is None or n%o else j+P.vp(n,t)
   if v<=d and not any((n%y==0 if r%y==1 else pow(r,n,y)==1) for y in ban):
    bound=Fraction(powr,t**(w*v));lowest=bound if lowest is None else min(bound,lowest)
   h+=2;powr*=r*r
  if lowest is None:impossible=True;break
  paid=max([Fraction(1)]+[Fraction(t**(w*min(v,d)),u**h) for u,h,v in L if u==r]); assert lowest*paid>=1
  gamma*=lowest*paid;rec.append([r,c])
 z=max(X*D,Fraction(X*t**(w*d),F)*gamma,Fraction(X*D*t**((w-1)*d),p**(e-b)*F)*gamma);num=(z.numerator+z.denominator-1)//z.denominator
 return [len(str(num))-1,impossible or z>B,rec]

def main():
 src=load(H/'Odd.json');out={}
 for k,v in src.items():
  p,e=map(int,k.split(':'));t=v['t'];fs={f:price(p,e,t,int(f),v['weight'],v['orders'],v['loss_table']) for f,x in v['firsts'].items() if not x[1]};out[k]=fs; print(k,'extended',[(f,x[0]) for f,x in fs.items() if x[1]],flush=True)
 return out
if __name__=='__main__':
 if not __debug__:raise SystemExit('no -O')
 ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true');args=ap.parse_args();d=main();p=H/'Surplus.json'
 if args.write:p.write_text(json.dumps(d,separators=(',',':'))+'\n')
 else:assert load(p)==d
