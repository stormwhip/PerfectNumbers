"""For each direct 3-row valuation at h=192 restrict all Euler exponents at q fixed to one of the named necessary alternatives; uniform alpha cut (not a first closure)."""
from math import prod,gcd
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Subrows import candidates,rough
from Root31Arithmetic import hs,B,S,val
from Root31Leaves import classify
# If Euler q is known forced q and one of the odd part primes in this named row, q>=5 and q^a from N. For every named odd q, fixed constrained outputs A times real Euler sigma and base power correction; never use exponent-equal q^a precharge plus same q from output twice.
def run():
 dep={};wins=0
 for h in hs:
  if h in (172,280):continue
  A,Z,rs=rough(h);p=max(rs);w={}
  for e,L,D in candidates(h)[0]:
   if e%2:continue
   row=classify(((31,2),(331,h),(p,e)))
   if row is None:continue
   fixed,lock,X,dd,known,lb=row;assert not lock;sp={}
   for q,m in known.items():
    if q%4!=1 or gcd(q+1,7*11*19)>1:continue
    f=m+(1-m)%4;allowed=[];direct=[];vv=X*dd//q**m;F0=prod(S(x,y) for x,y in fixed.items())
    while vv*q**f<=B:
     v=vv*q**f;direct.append(f);wq=S(q,f)//2
     if gcd(wq,7*11*19)>1 or any(val(wq,t)+val(F0,t)>a for t,a in fixed.items()):f+=4;continue
     for t in fixed:wq//=t**val(wq,t)
     gain=1
     for t,c in known.items():
      if t!=q and (c+val(wq,t))%2:gain*=t
     if v*wq*gain<=B:allowed.append(f)
     f+=4
    removed=len(direct)-len(allowed)
    if removed:sp[str(q)]={'removed':removed,'remaining_max':max(allowed,default=0),'remaining_count':len(allowed)};wins+=removed
   if sp:w[str(e)]=sp
  dep[str(h)]=w;print(h,len(w),'total individual alpha cuts',wins,flush=True)
 return dep
if __name__=='__main__':
 assert __debug__;out=run();f=HERE/'Root31EulerCut.json'
 if '--save' in sys.argv:f.write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==out
