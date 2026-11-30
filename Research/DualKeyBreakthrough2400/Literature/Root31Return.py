"""Stronger conditional third-axis split using already paid P: one ordinary supplier 3 has bounded 331-flow and emits outside the current column set. All q-location and low-spot cases explicitly retained."""
from pathlib import Path
from math import prod,gcd,isqrt
from functools import cache
import json,sys,time
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Subrows import candidates,rough
from Root31Arithmetic import hs,B,S,val,RT
from Root31Leaves import classify
from Root31Forest import strip
# For non-3 pivots, 3 already forced; entire row factorized only for divisibility against exact fixed columns. Lower bound N>=prefix times (3^(f-v3A))*sigma(3^f)_off. Add every other named odd correction AFTER conditioning, then choose Euler discount. No factor database needed.
@cache
def third(f):return S(3,f)
def go():
 tab={}
 for h in hs:
  if h in (172,280,192):continue
  A,Z,rs=rough(h);p=max(rs);vals={}
  for e,L,D in candidates(h)[0]:
   P=((31,2),(331,h),(p,e));R=classify(P)
   if R is None:vals[e]=None;continue
   fixed,lock,X,C,dd,sl=R;c=val(C,3);assert c>=1
   # Improve non-3 input only by taking uniform over all true 3 exponents. For high k use monotone income: sigma(3^k) >3^k; all fixed target capacities bounded by product X, so denominator <= X. For speed combine simple Hensel cap at 31,331,p for a=3 and optional LTE length.
   # For b|sigma(3^k), b fixed prime t: valuation depends on 3^(t-1). For large p computing this power is infeasible; account by full capacity p^e. For 31 and331 use truncated multiplicative order and bounded LTE. For any k, combined length parts multiply to <=k+1 (31,331 distinct). This tail is independent of support sharing.
   cap=31**min(2,val(3**30-1,31))*331**min(h-1,val(3**330-1,331))*p**e;inf=B+1;f=c+c%2
   while True:
    # tail monotonically increasing from current f; 3^f / (f+1) strictly increasing. 3^(f-c) likewise monotone.
    if L*3**(2*f-c)//((f+1)*cap)>=inf or L*3**(f-c)>=inf:break
    g=third(f)
    if gcd(g,7*11*19)==1 and val(g,31)+val(prod(S(q,b)//(1+b%2) for q,b in P),31)<=2 and val(g,331)+val(prod(S(q,b)//(1+b%2) for q,b in P),331)<=h and val(g,p)<=e-val(A,p):
     core=L*3**(f-c)*strip(g,31*331*p);inf=min(inf,core)
    f+=2
   v=max(sl,inf);vals[e]=None if v>B else len(str(v))-1
  tab[str(h)]=vals;print(h,'closed',sum(v is None for v in vals.values()),'floor',min(v for v in vals.values() if v is not None),flush=True)
 return tab
if __name__=='__main__':
 assert __debug__;x=go();f=HERE/'Root31Return.json'
 if '--save' in sys.argv:f.write_text(json.dumps(x,separators=(',',':'))+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==json.loads(json.dumps(x))
