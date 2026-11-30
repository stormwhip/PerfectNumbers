"""Independent max(base,inflow), unconstrained-column cost and one-coupon minimum. Candidate list only from public prime banks."""
from pathlib import Path
import sys,json
from math import prod,gcd
from functools import cache
here=Path(__file__).resolve().parent; sys.path.insert(0,str(here)); from Frozen import B,domain,T,Q,sig,run
old=here.parents[1]/'Conserved2400/E';sys.path.insert(0,str(old));import AllHeads as hints
A=here.parent/'A';pr=set(json.loads((A/'Primes.json').read_bytes())['primes'])|set(sum(json.loads((old/'NextBank.json').read_bytes()).values(),[]))|set(hints.ROOT+hints.SMALL+sum(hints.FACT.values(),[]));pr.discard(2)
@cache
def drop(n,fixed):
 while (d:=gcd(n,fixed))>1:n//=d
 return n

def price(rows):
 F=prod(sig(p,e) for p,e in rows);F//=F&-F; X=prod(p**e for p,e in rows);Frem=drop(F,X);rr=sorted(p for p in pr if Frem%p==0);basis=prod(rr);base=X*drop(Frem,basis);cost=[base]; odd=any(e%2 for p,e in rows)
 for p in rr:
  v=0
  while Frem%p==0:Frem//=p;v+=1
  pair=[]
  for step,start in ((2,0),(4,1)):
   if step==4 and (odd or p%4!=1):pair.append(B+1);continue
   a=v+(start-v)%step;opts=[p**(a+6*step)]
   for e in range(a,a+6*step,step):
    z=sig(p,e);z//=z&-z
    if z%19 and all(F*z%r**(k+1) for r,k in rows):opts.append(p**e*drop(z,basis*X))
   pair.append(min(opts))
  cost=[cost[0]*pair[0]]+[w*pair[0] for w in cost[1:]]+[cost[0]*pair[1]]
 return min(cost)
if __name__=='__main__':
 rest,_=run();data=json.loads((A/'Rows.json').read_bytes());assert set(data)=={f'{f},{k}' for f,ks in rest.items() for k in ks};tot=skip=0
 for tag,r in data.items():
  f,k=map(int,tag.split(','));rows=[(7,34),(T,f),(Q[f],k)];z=int(r['pivot']);ss,t=domain(rows,z,[19]);assert len(ss)==r['direct'] and t==r['tail'],(tag,t,r['tail']);seen=set(r['remain']);assert seen<=ss and len(ss-seen)==r['closed'];assert price(rows)<=B
  for j in ss-seen:assert price(rows+[(z,j)])>B,(tag,j)
  tot+=len(ss);skip+=len(ss-seen)
 print('direct',tot,'new tariff rejects',skip,'not rejected by packet',tot-skip)
