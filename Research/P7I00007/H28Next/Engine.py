"""Common exact prefix bound, independent from the search bank."""
import sys,json
from functools import cache
from math import prod,gcd
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path[:0]=[str(R/'Nov25/Compose'),str(R/'ProofTreeV22')];import Compose as C
from BigPrime import prime64,certify_ecpp
P=4534166740403;B=10**2400;A=166483694296179295853;Y=97596700440839207;Q=2*P**19-1;f0=((7,18),(P,28));branches={'3':((3,),(5,19)),'5':((5,),(3,19)),'n':((),(3,5,19))};load=lambda p:json.loads(p.read_bytes());s=cache(C.sigma); val=C.valuation
@cache
def maybe(n):
 if n<Q:return False
 if n%2!=1:raise ValueError('odd sigma required')
 # q=1 mod 4 and q=-1 mod P^19, so k=n/q is n mod 4 and -n mod P^19.
 pi=P**19;m=(-n)%pi;m+=pi*(((n-m)*pow(pi,-1,4))%4);m=m or 4*pi;lim=n//Q
 if m>lim:return False
 if m+4*pi<=lim:return True
 return n%m==0 and (n//m)%4==1

def prepare(b,rows):
 pres,bad=branches[b];F=dict(f0+tuple(rows));assert len(F)==2+len(rows);X=prod(z**e for z,e in F.items());S=prod(s(z,e) for z,e in F.items());D=C.nonsupport(S,prod(F));qext=not any(maybe(s(z,e)) for z,e in rows);raw=X*D*(Q if qext else 1)
 if raw>B or S>2*X or gcd(S,prod(bad))>1 or any(S%z**(e+1)==0 for z,e in F.items()):return None
 return pres,bad,F,X,S,D,qext

def price(st,K,edges,record=False):
 pres,bad,F,X,S,D,qext=st;U=prod(F)*D*prod(K)*prod(c for c,z in edges); children={};assert all(z<Q for z in K) and all(c<Q for c,z in edges)
 for c,z in edges:children.setdefault(z,[]).append(c)
 witness={};demand={z:val(D,z) for z in K};exact=[(z,z**(e+1)) for z,e in F.items()];base=X*D//prod(z**e for z,e in demand.items())*(Q if qext else 1)
 @cache
 def local(z,h):
  k=max(2,h+h%2);t=z**k;best=B+1;arg=None
  while t<best:
   ns=s(z,k)
   if gcd(ns,prod(bad))==1 and all((S*ns)%v for p,v in exact):
    ext=C.nonsupport(ns,U); cs=[(c,val(ns,c)) for c in children.get(z,()) if ns%c==0];v=t*(1 if qext and maybe(ext) else ext)*prod(local(c,e) for c,e in cs)
    if v<best:best=v;arg=(k,cs)
   t*=z*z;k+=2
  witness[z,h]=arg;return best
 vals=[local(z,demand[z]) for z in K];cost=base*prod(vals)
 if record:
  live=[]
  def walk(z,h):
   pick=witness[z,h];
   if pick:
    k,cs=pick;live.append((z,k))
    for c,e in cs:walk(c,e)
  for z in K:walk(z,demand[z])
  return cost,live,dict(zip(K,vals))
 return cost

def forest(st,bank,pool):
 pres,bad,F,X,S,D,qext=st; K={z for z in bank if z not in F and z not in bad and D%z==0};K.update(z for z in pres if z not in F);active=set(K);choices=[];layer=sorted(K,reverse=True)
 while layer:
  nxt=[]
  for z in layer:
   for c in pool.get(z,()):
    if c not in active and c not in F and c not in bad and D%c and c<Q:
     active.add(c);choices.append((c,z));nxt.append(c)
  layer=sorted(nxt,reverse=True)
 return sorted(K),choices
