"""Certify h46 forest + disjoint output regardless of unnamed Euler supplier."""
from pathlib import Path
from functools import cache
from math import gcd,prod,log10
import json,sys
H=Path(__file__).resolve().parent;J=H.parent/'Joint';sys.path.insert(0,str(J));import Replay as K
P,T,W=K.P,K.T,1292257026677746499683;A=K.A//W;X,B=K.X,K.B;roots=(419,T,W)
def calc():
 assert __debug__ and A*W==K.A and A%W!=0 and gcd(A,7*P*T*419)==1
 bk=json.loads((H/'Growth.json').read_bytes());R=H.parents[1];old=json.loads((R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json').read_bytes())['ecpp'];reg=json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']|old
 @cache
 def prime(c):
  if c<2**64:return K.prime64(c)
  if str(c) in reg:return K.certify_ecpp(c,reg[str(c)])
  rows=bk['pock'][str(c)];qs=set();F=1
  for q,e,a in rows:
   assert q not in qs and e>=1 and 1<q<c and prime(q);qs.add(q);F*=q**e;assert pow(a,c-1,c)==1 and gcd(pow(a,(c-1)//q,c)-1,c)==1
  return F*F>c and (c-1)%F==0
 nodes=set(roots);ch={}
 for c,z in bk['edges']:
  assert c not in nodes and z in nodes;nodes.add(c);ch.setdefault(z,[]).append(c)
 assert all(prime(z) and z not in (2,7,19,P) and A%z and z<2*P**39-1 and pow(z,247,P)!=1 for z in nodes)
 # A admits repeated factors. Strip gcd to exhaustion (not just once).
 assert all(z<2*P**37-1 for z in nodes)
 assert (7**19-1)*13*31>2*6*7**18*9*25 # even ordinary 3 and 5 cannot coexist
 U=2*7*P*A*prod(nodes);Q0=2*P**37-1
 def strip(s):
  while (u:=gcd(s,U))>1:s//=u
  return s
 @cache
 def mass(z,ban,pure):
  best=10**370;e=2
  while (v:=z**e)<best:
   s=(v*z-1)//(z-1)
   assert s<Q0 # fully covers the computed minimum; above monotone tail, input suffices
   if gcd(s,ban)==1:
    b=v*prod(mass(c,ban,pure) for c in ch.get(z,[]) if s%c==0)
    if not pure:b*=strip(s)
    best=min(best,b)
   e+=2
  return best
 cases={};
 for ban in (19,57,95,285):
  pure=[mass(z,ban,True) for z in roots];mixed=[mass(z,ban,False) for z in roots];m=prod(mixed);print(ban,len(nodes),[round(log10(z),3) for z in mixed],round(log10(m),3),flush=True)
  cases[ban]=dict(pure=pure,mixed=mixed,direct=[i for i in range(37,46) if X*(2*P**i-1)*A*m>B]);
 return cases
if __name__=='__main__':
 d=calc();print([(b,row['direct']) for b,row in d.items()]);path=H/'Cases.json'
 if sys.argv[1:]==['--write']:path.write_text(json.dumps(d,separators=(',',':'))+'\n')
 else:assert not sys.argv[1:] and d=={int(k):v for k,v in json.loads(path.read_bytes()).items()}
