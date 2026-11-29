"""Cold independent check of two extra fibres. Brute enumerate h without LTE; no surplus code."""
from pathlib import Path
from math import prod,isqrt,gcd
from fractions import Fraction
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[1]/'F'));import BatchAudit as Q
if not __debug__:raise SystemExit('no -O')
old=json.loads((H/'Odd.json').read_bytes()); packet=json.loads((H/'Surplus.json').read_bytes()); total=0
for k,firsts in packet.items():
 for fstring,(floor,closed,rs) in firsts.items():
  if not closed:continue
  f=int(fstring);p,e=map(int,k.split(':'));t=old[k]['t'];w=old[k]['weight'];assert not old[k]['firsts'][fstring][1] and t%4==f%4==1 and Q.prime(t)
  R=Q.gsum(p,e);S=R*Q.gsum(t,f);X=p**e*t**f;a=Q.val(S,t);assert a==Q.val(R,t);d=f-a;b=Q.val(S,p);D=S//(2*p**b*t**a);assert Q.val(S,2)==1 and gcd(D,X)==1
  bans=Q.ORDER[:Q.ORDER.index(p)];loss=Q.losses(t,d,w,set(bans)|{p,t});known={r for r,c in rs};assert len(known)==len(rs);lossF=prod((max(Fraction(1),Fraction(t**(w*min(v,d)),r**h)) for r,h,v in loss if r not in known and isqrt(r)**2!=r),start=Fraction(1));m=Fraction(1)
  for r,c in rs:
   assert r>2 and r<100000 and all(r%d for d in range(2,isqrt(r)+1)) and Q.val(D,r)==c
   cap=Q.B//(X*(D//r**c));z=r**(c+c%2);h=c+c%2;minimum=None
   while z<=cap:
    T=(z*r-1)//(r-1);j=Q.val(T,t)
    if j<=d and all(T%u for u in bans):
     fraction=Fraction(z,t**(w*j));minimum=fraction if minimum is None else min(minimum,fraction)
    h+=2;z*=r*r
   assert minimum is not None;m*=minimum
  z=max(X*D,Fraction(X*t**(w*d),lossF)*m,Fraction(X*D*t**((w-1)*d),p**(e-b)*lossF)*m);assert z>Q.B and len(str((z.numerator+z.denominator-1)//z.denominator))-1==floor
  print('PASS',p,e,t,f,'floor',floor,'exact brute integer plus independent generic losses');total+=1
assert total==2
