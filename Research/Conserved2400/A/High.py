"""Replay purely ordinary support as a mandatory disjoint mass; reapply signed high-s bounds."""
from pathlib import Path
from functools import cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Check import *
X=7**906;W=7*X;B=10**2400;C=10**7;TBL=json.loads((P/'linout115from3.json').read_text());labels={3}

def mass(t,fs,fx):
 bs=fs|fx.keys();fixed=prod(p**h for p,h in fx.items());V=fixed*prod(p*p for p in fs)
 if t is True:
  I=lambda p,h:F(sigma(p,h),p**h)
  if 19 in bs or I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)>2:return B+1
  return V
 p=t['p'];H=t['stop'];assert p in fs and H>=2 and H%2==0;L=V*p**(H-2)
 for h in range(2,H,2):
  ds,node=t['row'][str(h)]; assert all(prime(x) and A%x and x not in (7,2) and sigma(p,h)%x==0 for x in ds);labels.update(ds);L=min(L,mass(node,(fs|set(ds))-{p}-fx.keys(),{**fx,p:h}))
 return L
@cache
def root(n,k):
 if k==1:return n
 v=1<<((n.bit_length()+k-1)//k)
 while True:
  z=((k-1)*v+n//v**(k-1))//k
  if z>=v:return v
  v=z

def run(deep=0):
 if deep:
  from ThreeDeep import calc
  base,L,labels2=calc(deep);J=0
  while 2*base>10**111*7**(J+1):J+=1
  J+=1
  maxc=2 if J-4>=120 else 3
  assert J-4>=(120 if maxc==2 else 79)
  sys.path.insert(0,str(P.parent/'Lead'));from Multiplicity import run as mult;mult(maxc+1,120 if maxc==2 else 79)
 else:L=mass(TBL,{3},{});J=48
 print('mass floor',len(str(L))-1,L,flush=True)
 assert all((p+1)%7**116 and v(p*p+p+1)<=4 for p in labels)
 # Joint supplier at s>=162 emits >=48. No label can emit even 9 since h<=5100, LTE length adds <=4.
 assert 3**5101>B and 7**5>5101
 # r^h emits q times 7^j; costs 2/3 q*7^48. For interior prime r, j=t+v7(h+1), t<=254 and v7(h+1)<=4, r>C*7^(j-4). If j>=144 then r^2 does not divide A.
 def poss(s):
  Y=7**s;Q=2*Y-1;T=B//(X*A*L*Q);Z=Y*7**J;outside=3*T>=2*C*Q*7**J
  out=[];R=C*7**(J-4);c=1
  # At least three distinct A-primes (historical all-Euler theorem ThreeFactors.md).
  while R**c*C**2<=A and (not deep or c<=maxc):
   h=c+c%2
   while X*Q*L*R**h<=B and R**(h-c)<=T:
    if (h+1)%3: h+=2;continue
    lo=max(R+1,root((2*Q*7**J-1)//3,h)+1);hi=root(A//C**2,c)
    # All A-primes other than r still occur in ordinary even exponents; A nonsquare, so when c even at least one other odd multiplicity pays >C beyond A.
    assert A%5==2
    T0=T//C if c%2==0 else T
    if h>c:hi=min(hi,root(T0,h-c))
    QQ=Q
    if hi>=lo and h==8:
     # Exact Phi3/Phi9 split: if q|Phi3 then 7^j q|Phi3. Otherwise q|Phi9 and Phi9=3 mod 7^j.
     from Phi import md
     J0=7**J;Q9=2*md(s,9)*Y-1
     A3=hi*hi+hi+1;A9=hi**6+hi**3+1
     if A3<Q*J0:
      if A9<Q9*(J0-3):h+=2;continue
      QQ=Q9;T0=B//(X*A*L*QQ*(C if c%2==0 else 1));lo=max(lo,root(QQ*(J0-3)//3,6)+1)
      if h>c:hi=min(hi,root(T0,h-c))
      # With a=min(c,6), D'=(W-1)/r^a, E=D'(r^3+1+w9)-r^(6-a)
      # is a NONZERO multiple of Y. Each positive term decreases with r if a>=3.
      a=min(c,6);g=6-a
      # D' r^3 <= W*max(lo^(3-a),hi^(3-a)), D' w9 <= (W/Q9)*(r^g+r^(3-a)+r^(-a)).
      from fractions import Fraction
      z=Fraction(1,lo**a);z3=(Fraction(1,lo**(a-3)) if a>=3 else hi**(3-a));up=W*(z3+z)+Fraction(W,QQ)*(hi**g+z3+z)
      if up<Y and hi**g<Y:h+=2;continue
    if hi>=lo:
     # dual congruence determines at most two CRT classes per depth; depths>=44 cover all.
     M=7**(J-4);rr=[pow(a,7**(J-5),M) for a in (2,4)];mod=1814*M
     res=[a+M*((1-a)*pow(M,-1,1814)%1814) for a in rr]
     if not any((lo-x+mod-1)//mod<=(hi-x)//mod for x in res):h+=2;continue
     if h==2 and c==2 and (18*A)**2+9*A*Q<Y*Q**2:h+=2;continue
     if 3*W*T0<Z*QQ and 3*T0<2*Z:hi=min(hi,2*(W//Z)+1)
     if hi>=lo:
      d=h+1-c;Dh=6*(A//lo**c);pos=(W-1)*hi**d//(QQ*Z);neg=(QQ*hi**d+(QQ+1)*Dh)//(QQ*Z);r0=(-1-6*A)*pow(Z,-1,1814)%1814
      if (r0 or 1814)<=pos or ((-r0)%1814 or 1814)<=neg:
       from Phi import any_order
       if s<540 or any_order(s,h,c,lo,hi,T0,L,C,A,X,W,B):out.append((h,c))
    h+=2
   c+=1
  return outside,out
 rows={s:poss(s) for s in range(116 if deep else 162,680)};print('exterior s upper',max(s for s,(o,cs) in rows.items() if o),'all s upper',max(s for s,(o,cs) in rows.items() if o or cs));print('at end',[(s,r) for s,r in rows.items() if s>550 and (r[0] or r[1])][-10:])
 if deep:return rows
 assert max(s for s,(o,cs) in rows.items() if o)==395 and max(s for s,(o,cs) in rows.items() if o or cs)==587
 assert all(rows[s]==(False,[(8,6),(14,11)]) for s in range(578,588));return rows
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires asserts')
 run(int(sys.argv[1]) if len(sys.argv)>1 else 0)
