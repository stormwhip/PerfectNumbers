"""Targeted forest discovery for the remaining f24 child; outputs are untrusted."""
import sys,json,math,itertools,functools,time
from pathlib import Path
H=Path(__file__).resolve().parent; R=H.parents[1]; sys.path.insert(0,str(R/'Research/Key11x6'))
import Verify as V
V.bind(R); C=V.C
OLD=json.loads((R/'Research/Key11x6/Stage2/F24Only6.json').read_bytes()); P=OLD['proof']['pivot']; ROWS=[(11,6),(45319,24),(P,6)]
ROOT=sorted(set(OLD['proof']['aux']['roots'])-{P}|{37343629,13297873}); HEAD=32
P64=2**64

def prepare():
 import sympy as sp
 from gmpy2 import gcd as gg,mpz
 def strip(x,u):
  while (g:=gg(x,u))>1:x//=g
  return int(x)
 C.nonsupport=strip; C.gcd=gg
 global prime_bank, pock
 pr=V.V.load_banks();prime_bank=set(pr.ecpp)|set(pr.pock)|set(map(int,OLD['ecpp']))|set(map(int,OLD['pocklington'])); pock={}
 @functools.cache
 def accept(n):
  if n in prime_bank or (n<P64 and sp.isprime(n)):return True
  if n.bit_length()>1024 or not sp.isprime(n):return False
  known={int(p):e for p,e in sp.factorint(n-1,limit=1200).items() if accept(int(p))}; F=math.prod(p**e for p,e in known.items());
  if F*F<=n:return False
  w={str(p):next(a for a in range(2,300) if pow(a,n-1,n)==1 and math.gcd(pow(a,(n-1)//p,n)-1,n)==1) for p in known};pock[n]={'factors':list(known.items()),'witness':w};return True
 @functools.cache
 def factor(n):
  if n==1:return ()
  if accept(n):return (n,)
  return tuple(int(z) for z in sp.factorint(n,limit=1200) if accept(int(z)))
 return factor

def scout(pr,ab,factor, rounds=150):
 st=C.State(ROWS,present=pr,absent=ab);roots=sorted(set(ROOT)|set(pr)); ban=set(roots)|set(st.rows)|set(st.bad)
 edges={}; visited=set(); best=0; history=[]; initial=None
 for i in range(rounds+1):
  ff=C.Forest(st,roots,list(edges.items()),HEAD,record=True);v,mark=ff.lower();w=list(ff.witness(mark)); floor=len(str(v))-1
  if initial is None:initial=floor
  if v>best:
   best=v; cert=dict(method='forest',roots=roots,head=HEAD,owners=list(edges.items()),floor=floor)
  if i%10==0 or floor>=2400: print('trial',pr,ab,i,len(edges),floor,flush=True)
  if v>V.B:break
  candidates=[]
  for z,e,n in w:
   if (z,e) in visited or not n:continue
   visited.add((z,e))
   for q in factor(int(n)):
    if q not in ban and q not in edges:candidates.append((q,z,e))
  if not candidates:break
  # Each factor is taken only on the current minimizing branch, largest first.
  for q,z,e in sorted(candidates,reverse=True):edges.setdefault(q,z)
  history.append([i,floor,mark,sorted(candidates,reverse=True)[:4]])
 return dict(present=pr,absent=ab,initial=initial,cert=cert,history=history)

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--pr',type=int,nargs='*',default=[]);p.add_argument('--ab',type=int,nargs='*',default=[]);p.add_argument('--rounds',type=int,default=120);p.add_argument('--out',required=True);a=p.parse_args();factor=prepare();d=scout(a.pr,a.ab,factor,a.rounds);d['pock']=pock;(H/a.out).write_text(json.dumps(d)+'\n'); print('best',d['cert']['floor'])
