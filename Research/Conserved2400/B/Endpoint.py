"""Exact endpoint no-five support costs. Forest edges are hints from the 970 archive, not its conclusions."""
from pathlib import Path
from math import gcd,prod
from functools import cache
from collections import defaultdict
import sys,zipfile,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent));from Check import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ARC=ROOT/'FinalSprint/Root3x970Full.zip';BOOK=ROOT/'P3I00193Review/Candidate/P3E1162Complete.json';Q=2*X-1
sys.path.insert(0,str(ROOT/'Session20261126/Joint'));from EC import ecprime
Z=zipfile.ZipFile(ARC);cells=json.loads(BOOK.read_bytes())['cell10']
@cache
def prime(n):
 if n<2**64:return prime64(n)
 k='next970/ec/'+hashlib.sha256(str(n).encode()).hexdigest()
 if k not in Z.NameToInfo:return False
 return ecprime(n,json.loads(Z.read(k)),lambda t: t==2 or t>=3 and t%2 and prime64(t))
@cache
def nosource(p):
 x=p*p;n=x+p+1
 while X*A*x*n<=B:
  if gcd(n,3*bad)==1 and ((-n)%X or X)*Q<=n:return False
  x*=p*p;n=n*p*p+p+1
 return True

def forest(cell,mode):
 c=cells[cell];roots=c['present'];forbid=prod(c['absent_extra'])*bad*3
 path=f'next970/nforests/{cell}-{mode}.json'
 if path not in Z.NameToInfo:path=f'next970/nforests/{cell}-0.json'
 if path in Z.NameToInfo:ow=dict(json.loads(Z.read(path))['ow'])
 else:ow={t:int(p) for p,ls in ((c['forest'] or {}).get('edges') or {}).items() for t in ls}
 # Keep only certified, non-Euler, non-emitter, external roots/descendants.
 good=lambda p: (p<Q and A%p and prime(p) and (mode or nosource(p)))
 assert all(good(p) for p in roots);live=set(roots);edges=defaultdict(list)
 assert not set(roots)&set(ow)
 todo=list(roots)
 children=defaultdict(list)
 for t,p in ow.items():children[p].append(t)
 while todo:
  p=todo.pop()
  for t in children[p]:
   if not good(t):continue
   assert t not in live;live.add(t);todo.append(t);edges[p].append(t)
 P=prod(live);cap=10**900
 @cache
 def node(p,k):
  h=max(2,k+(k%2));x=p**h;best=cap
  while x<best:
   n=(x*p-1)//(p-1)
   if gcd(n,forbid)==1:
    z=n
    while (g:=gcd(z,A*P))>1:z//=g
    # An internal emitter is in A; it has been stripped. External-emitter output x cannot contain r? Only charge proved nosource primes, omitted here.
    if not mode or z>=Q:z=1
    v=x*z
    for t in edges[p]:
     if v>=best:break
     e=0;u=n
     while u%t==0:e+=1;u//=t
     if e:v*=node(t,e)
    best=min(best,v)
   h+=2;x*=p*p
  return best
 return prod(node(p,1) for p in roots),len(live)

if __name__=='__main__':
 assert __debug__;args=list(map(int,sys.argv[1:]));mode=args[0] if args else 1
 base=X*Q*max(A*R,2*Q//3,Q*X*A//(max(W,Q)*7)) if mode else 2*X*Q**2*A*R//3
 for i in (args[1:] or range(12)):
  f,n=forest(i,mode);print(mode,i,n,len(str(f*base))-1,flush=True)
