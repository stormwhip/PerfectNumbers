"""Offline third-pivot + simultaneous outgoing-output tariff. Run with python -B Verify.py. No discovery dependency."""
from pathlib import Path
from functools import cache
from math import prod,gcd
import json,sys
sys.set_int_max_str_digits(0)
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parents[1]/'Conserved2400/E'))
from Remainder import replay
from Reroot import A
from VerifyForest import exact_state
B=10**2400; T=A.T
bank=json.loads((H/'Primes.json').read_bytes());ec=A.Recheck(bank['ecpp'],{});assert all(ec.prime(p) for p in bank['primes'])
oldbank=json.loads((H.parents[1]/'Conserved2400/E/NextBank.json').read_bytes());oldpr={p for l in oldbank.values() for p in l if p>2};oc=A.Recheck(json.loads((H.parents[1]/'Conserved2400/E/NextChains.json').read_bytes()),{});assert all(oc.prime(p) for p in oldpr)
# Candidates do not become inputs unless proven prime and actually dividing S.
P=sorted(set(bank['primes'])|oldpr|set(A.ROOT)|set(sum(A.FACT.values(),[]))|set(A.SMALL));assert all(p in oldpr or p in bank['primes'] or A.check(p) for p in P)
@cache
def strip(x,y):
 while (g:=gcd(x,y))>1:x//=g
 return x
@cache
def S(p,h):return (pow(p,h+1)-1)//(p-1)
def val(x,p):
 v=0
 while x%p==0:x//=p;v+=1
 return v
@cache
def roots(d):return tuple(p for p in P if d%p==0)
def tariff(pk,hd=6):
 live,X,D,n=exact_state(pk,(19,));assert live
 raw=prod(S(p,e) for p,e in pk);rs=roots(D);h={p:val(D,p) for p in rs};pool=prod(rs)*prod(p for p,e in pk);base=X*strip(D,pool);pre=prod(S(p,e)//(2 if e%2 else 1) for p,e in pk)
 # Strip all named primes, and multiply anonymous outputs even if they overlap: sigma multiplicities add. No charge of unknown-input mass.
 def cost(p,odd):
  a=h[p];step=4 if odd else 2;e=a+((1-a)%4 if odd else a%2);best=B+1
  for _ in range(hd):
   inp=p**e
   if inp>=best:return best
   out=S(p,e)//(2 if odd else 1)
   if out%19 and all(pre*out%r**(k+1) for r,k in pk):
    best=min(best,inp*strip(out,pool))
   e+=step
  return min(best,p**e)
 cs={p:cost(p,False) for p in rs};z=base*prod(cs.values());return min([z]+[z//cs[p]*cost(p,True) for p in rs if not n and p%4==1])
def row(f,k):
 pk=[(7,34),(T,f),(A.Q[f],k)];s=A.C.State(pk);z=max(roots(s.D));cut=tariff(pk)>B
 if cut:return {'pivot':str(z),'whole':True}
 opts,tail=A.child_domain(pk,(19,),z);remain=[int(j) for j,p in opts.items() if tariff(p)<=B];return {'pivot':str(z),'direct':len(opts),'tail':tail,'remain':remain,'closed':len(opts)-len(remain)}
if __name__=='__main__':
 assert __debug__;d=replay();out={}
 for f,ks in d.items():
  for k in ks:
   ans=row(f,k);out[f'{f},{k}']=ans;print(f,k,ans,flush=True)
 if '--save' in sys.argv:(H/'Rows.json').write_text(json.dumps(out,indent=1)+'\n')
 else:assert out==json.loads((H/'Rows.json').read_bytes())
