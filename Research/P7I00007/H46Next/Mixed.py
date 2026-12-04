"""Exact output vs pure support experiment; roots/ownership certified by Joint.Replay."""
from functools import cache
from pathlib import Path
from math import gcd,prod,log10
import json,sys
H=Path(__file__).resolve().parent;J=H.parent/'Joint';sys.path.insert(0,str(J));import Replay as K
P,T,A,X,B=K.P,K.T,K.A,K.X,K.B
G=json.loads((J/'Book46.json').read_bytes());nodes={419,T};ch={}
for c,z in G['edges']:nodes.add(c);ch.setdefault(z,[]).append(c)
U=2*7*P*A*prod(nodes)
def strip(n):
 while (m:=gcd(n,U))>1:n//=m
 return n
@cache
def f(z,ban,which):
 # Ordinary input bases and isolated output valuations. sigma of all input rows divides 2N.
 best=(10**399,0,[]);e=2
 while (w:=z**e)<best[0]:
  s=(w*z-1)//(z-1)
  if gcd(s,ban)==1:
   kids=[c for c in ch.get(z,[]) if s%c==0]; b=w*prod(f(c,ban,which)[0] for c in kids)
   if which:b*=strip(s)
   if b<best[0]:best=(b,e,kids)
  e+=2
 return best
if __name__=='__main__':
 for ban in (19,19*3,19*5,19*3*5):
  costs=[f(z,ban,1) for z in (419,T)]; print(ban,[(round(log10(m),4),e) for m,e,_ in costs],flush=True)
