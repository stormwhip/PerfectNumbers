"""Second arithmetic for positive odd fibres, independent lift and gcd-VP formulas."""
from pathlib import Path
import sys,json
from math import gcd,isqrt,prod
from fractions import Fraction
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[1]/'F'));import BatchAudit as Q

def verify(t,p,e,w,fs):
 assert Q.prime(p) and Q.prime(t) and t%4==1 and t>3 and all(f%4==1 for f in fs)
 P=Q.gsum(p,e);a=Q.val(P,t);assert a>0 and (t>5100 or 3**(t-1)>=t**w)
 L=Q.losses(t,max(fs)-a,w,set(Q.ORDER[:Q.ORDER.index(p)])|{p,t});L=[v for v in L if isqrt(v[0])**2!=v[0]]
 for f in fs:
  d=f-a;assert d>=0;X=p**e*t**f;S=P*Q.gsum(t,f);assert Q.val(S,2)==1 and Q.val(S,t)==a;b=Q.val(S,p);assert b<=e
  D=S//(2*t**a*p**b);assert gcd(D,X)==1
  loss=prod((max(1,Fraction(t**(w*min(v,d)),r**h)) for r,h,v in L),start=Fraction(1))
  assert max(Fraction(X*D),Fraction(X*t**(w*d),loss),Fraction(X*D*t**((w-1)*d),p**(e-b)*loss))>Q.B,(p,e,t,f)
 return len(fs)
if __name__=='__main__':
 assert __debug__; Q.C.update(json.loads((H/'ExtraPratt.json').read_bytes()));Q.C.update(json.loads((H/'MorePratt.json').read_bytes()));n=0
 data=json.loads((H/'Odd.json').read_bytes());items=[(*map(int,k.split(':')),o['t'],o['weight'],[int(f) for f,v in o['firsts'].items() if v[1]]) for k,o in data.items()];
 if '--more' in sys.argv:
  data=json.loads((H/'More.json').read_bytes());items=[(*map(int,k.split(':')),o['weight'],[int(f) for f,v in o['direct_firsts'].items() if v[1]]) for k,o in data.items()]
 for p,e,t,w,fs in items:
  if fs:n+=verify(t,p,e,w,fs)
 print('PASS independent Teichmueller arithmetic: ',n,'positive odd fibres')
