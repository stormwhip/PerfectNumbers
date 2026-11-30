"""Check exact singleton 7:12 receipts using independent denominator-free abundance tests and exact frozen forest tails."""
from pathlib import Path
import sys,ast
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Single42 import *
from Tail import test as tailtest
from SingleTree import run

def independent(j,h):
 P={7:12,Q:42,173:j,3:h};U=prod(sig(p,e) for p,e in P.items());X=prod(p**e for p,e in P.items());L={p:0 for p in small if p not in P and not U%p};
 for p in L:
  n=U
  while n%p==0:n//=p;L[p]+=1
 for z in [None]+[p for p in L if p%4==1]:
  hh={p:(v+((1-v)%4) if p==z else v+v%2) for p,v in L.items()}
  if U*prod(sig(p,e) for p,e in hh.items())<=2*X*prod(p**e for p,e in hh.items()):return False
 return True

def verify(full=False):
 assert __debug__; jtree={int(l.split()[2]):int(l.split()[3]) for l in (H/'SingleTree.txt').read_text(encoding='utf-8-sig').splitlines() if 'None' not in l};total=0;remain={}
 for j,lo,hi in [(2,2,828),(6,8,170),(10,2,698)]:
  domain=set(range(lo,hi+1,2))-old[j];a={i for i in domain if independent(j,i)};u=a.copy();
  if j==6:
   assert set(jtree)<=domain and not a & set(jtree);u.update(jtree)
   if full:
    for k,w in jtree.items():assert run(j,k)==w
  if j==10:
   if full:assert tailtest(j,524)
   u|={i for i in domain if i>=524}
  total+=len(u);remain[j]=sorted(domain-u);print('SINGLE',j,len(domain),len(a),len(u),len(domain-u),flush=True)
 print('NET COVER',total,'REMAIN',sum(map(len,remain.values())),'within positive cube; separately j=2 also has absent 3');return remain
if __name__=='__main__':verify('--full' in sys.argv)
