"""Unordered exact ordinary three-root net price, ordinary adversarial row tails, no-three exclusions disabled."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from Check import *
from OrderCheck import au
B=10**2400;X=7**906

def calc(budget):
 ns=sp=0;labels=set()
 def w(t,fs,fx):
  nonlocal ns,sp
  ns+=1;bs=fs|fx.keys();labels.update(bs);v=prod(price(p,h) for p,h in fx.items())*prod(bare(p) for p in fs);v0=prod(p**h for p,h in fx.items())*prod(p*p for p in fs)
  if t is True:
   I=lambda p,h:F(sigma(p,h),p**h)
   if any(prod(sigma(p,f) for p,f in fx.items())%t**(h+1)==0 for t,h in fx.items()) or 19 in bs or I(7,906)*prod(I(p,fx.get(p,2)) for p in bs)>2 or(not fs and au(tuple(sorted(fx.items())),3)<2):return F(B),B
   return v,v0
  p=t['p'];H=t['stop'];assert p in fs and H>=2 and H%2==0 and set(map(int,t['row']))==set(range(2,H,2));sp+=1
  m=v*F(p**(H-2),(H+1)**2);m0=v0*p**(H-2)
  for hh,(xs,ch) in t['row'].items():
   h=int(hh);assert all(prime(x) and x not in (2,7) and A%x and sigma(p,h)%x==0 for x in xs);l,l0=w(ch,(fs|set(xs))-{p}-fx.keys(),{**fx,p:h});m=min(m,l);m0=min(m0,l0)
  return m,m0
 m,m0=w(json.loads((P/f'Ordnet{budget}-3.json').read_text()),{3},{});assert m>10**budget and m0>10**budget
 print('three deep',budget,ns,sp,len(labels),'Euler max',max(v(p+1) for p in labels if p%4==1),'cubic max',max(v(p*p+p+1) for p in labels));return m,m0,labels

def emitter(budget):
 m,m0,labels=calc(budget);M=7**116;assert max(v(p+1) for p in labels if p%4==1)<116 and 7**5>5101
 jcap=0
 while 2*m>10**111*7**(jcap+1):jcap+=1
 # label-specific precision: use depth 128 first. j<=t+4, hence 7^128>1e97*7^(t+4).
 small=0;d0=1
 maxt=max(v(p*p+p+1) for p in labels)
 while 7**d0<=10**69*7**(maxt+4):d0+=1
 d0=max(d0,116)
 M=7**d0;U=B//(X*A*(2*M-1));assert 3**5101>B
 for p in labels:
  z=S=1
  while p*p*z<=U:
   z*=p*p;S=S*p*p+p+1;j=v(S);assert j<=maxt+4;u=S//7**j;w=(-u)%M;small+=1
   if 0<w<10**69*7**j and u%w==0:
    q=u//w;assert q%4!=1 or q<2*M-1 or (q+1)%M
 if budget==220:
  # Global square PRICE U: r>=7^t/sqrt(U) via cubic lift exception table (even when h>2), paying at most 4 length units.
  U0=579125;assert 7**(6*(jcap+1)-32)*10**220>U0**4*10**111*7**679 and 7**(jcap-3)>U0
 print('three deep: s>=',d0,'implies every emitter j>=',jcap+1,'named exponents',small);return d0,jcap+1
if __name__=='__main__':
 if not __debug__:raise SystemExit('requires assertions')
 emitter(int(sys.argv[1]) if len(sys.argv)>1 else 220)
