"""Independent disjoint named child/parent prices for fixed-Euler second cells."""
import sys,json
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Owners import ROOT,T,S,B,reg,vp,gcd,prod,Fraction,check

def run(data):
 f,h=data['cell'];fixed={19:30,T:f,S[f]:h};assert sum(e%2 for e in fixed.values())==1 and all(r%4==e%4==1 for r,e in fixed.items() if e%2);X=prod(r**e for r,e in fixed.items());out=prod((r**(e+1)-1)//(r-1) for r,e in fixed.items());d=(out//(out&-out));d//=gcd(d,X);top=B//X;parents={int(r):tuple(map(int,ps)) for r,ps in data['children'].items()};assert parents and not (parents.keys()&fixed.keys()) and all(d%p==0 for p in parents);names=[*parents,*[p for ps in parents.values() for p in ps]];assert len(names)==len(set(names)) and not set(names)&fixed.keys() and all(reg(p) for p in names)
 @cache
 def prices(p,minimum,cap):
  rows=[];e=minimum+(minimum%2)
  while p**e<=cap:
   sig=(p**(e+1)-1)//(p-1)
   if all(vp(sig,r)+vp(out,r)<=b for r,b in fixed.items()):
    mult=T**vp(sig,T)*S[f]**vp(sig,S[f]);rows.append((sig,Fraction(p**e,mult*mult)))
   e+=2
  return rows
 baseline=check(f,h,parents,detail=True)[0];arr={p:prices(p,vp(d,p),top//(d//p**vp(d,p))) for p in parents};assert all(arr.values());lowest={p:min(w for _,w in rows) for p,rows in arr.items()};budget=baseline*prod(lowest.values());improve=[]
 for r,children in parents.items():
  vals=[]
  for sig,w in arr[r]:
   if budget*w>B*lowest[r]:continue
   extra=1
   for p in children:
    if sig%p:continue
    rows=prices(p,1,top);assert rows;extra*=max(1,min(cost for _,cost in rows))
   vals.append(w*extra/lowest[r])
  if not vals:return 'excluded at owner'
  improve.append(min(vals))
 price=budget*prod(improve);assert price>B;return len(str(price.numerator//price.denominator))-1
if __name__=='__main__':
 for f in sys.argv[1:]:
  packet=json.loads(Path(f).read_bytes());print('PASS',packet['cell'],run(packet),flush=True)
