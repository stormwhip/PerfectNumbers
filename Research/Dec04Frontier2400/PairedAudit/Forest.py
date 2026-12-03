"""Iterative reverse-topological evaluator, disjoint debit/DAG guards and independent generic losses."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Owners import vp,T,S,B,reg,check,Fraction,prod,gcd

def run(z):
 f,h=z['cell'];fixed={19:30,T:f,S[f]:h};assert sum(a%2 for a in fixed.values())==1 and all(p%4==a%4==1 for p,a in fixed.items() if a%2);base=prod(r**a for r,a in fixed.items());out=prod((r**(a+1)-1)//(r-1) for r,a in fixed.items());odd=out//(out&-out);d=odd//gcd(odd,base);roots=list(map(int,z['parents']));edges={int(r):list(map(int,cs)) for r,cs in z['edges'].items()};seq=roots[:];assert roots and all(d%r==0 for r in roots);seen=set(fixed)
 for r in seq:
  assert r not in seen and reg(r);seen.add(r);seq+=edges.get(r,[])
 assert set(edges)<=set(seq)
 costs={};cap=B//base
 for r in reversed(seq):
  isroot=r in roots;need=vp(d,r) if isroot else 1;lim=cap//(d//r**need) if isroot else cap;vals=[];a=need+need%2
  while r**a<=lim:
   sig=(r**(a+1)-1)//(r-1);children=[costs[t] for t in edges.get(r,()) if sig%t==0];a+=2
   if None in children or any(vp(sig,q)+vp(out,q)>e for q,e in fixed.items()):continue
   m=T**vp(sig,T)*S[f]**vp(sig,S[f]);w=Fraction(r**(a-2),m*m);vals.append((w if isroot else max(w,1))*prod(children))
  costs[r]=min(vals,default=None)
 if any(costs[r] is None for r in roots):return 'impossible mandatory root'
 b=check(f,h,roots,detail=True)[0]*prod(costs[r] for r in roots);assert b>B;return len(str(b.numerator//b.denominator))-1
if __name__=='__main__':
 for f in sys.argv[1:]:
  z=json.loads(Path(f).read_bytes());print('PASS',z['cell'],run(z),flush=True)
