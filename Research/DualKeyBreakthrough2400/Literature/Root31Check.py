"""Strict black-box hash and residual-domain invariants, independent arithmetic at all exact root/pivot rows; no search imports."""
from pathlib import Path
from math import prod,gcd
import json
P=Path(__file__).resolve().parent;B=10**2400
s=lambda p,e:sum(p**j for j in range(e+1)) if e<8 else (p**(e+1)-1)//(p-1)
def v(n,p):
 k=0
 while n%p==0:k+=1;n//=p
 return k
def domain(h,p):
 x=31**2*331**h;owed=3*s(331,h);vp=v(owed,p);assert vp>0;free=owed//p**vp;z=set()
 for k in range(1,10000):
  if x*free*p**k>B:break
  if k<vp or k%2 and (k%4!=1 or p%4!=1):continue
  y=s(p,k)//(1+k%2)
  if gcd(y,7*11*19)>1 or v(y,31)>2 or v(y,331)>h-1:continue
  y//=31**v(y,31)*331**v(y,331);n=x*p**k*free*y
  if n<=B:z.add(k)
 else:raise ValueError('tail')
 return z
def run():
 a=json.loads((P/'Root31Frozen.json').read_bytes());b=json.loads((P/'Root31Subrows.json').read_bytes());sums=[0,0]
 for key,row in a.items():
  h=int(key);p=b[key]['pivot'];dd=domain(h,p);cc=set(row['closed_second']);uu=set(row['remaining_second']);assert cc.isdisjoint(uu) and cc|uu==dd and len(dd)==row['direct'] and len(cc)==sum(row['counts_by_added_Leaves_Upgrade_Rich_Deep_Packet_Strong']);sums[0]+=len(cc);sums[1]+=len(dd)
 assert set(map(int,a))=={4,6,130,150,178,192,222,240,250,282};assert sums[1]==962;print('independent domain cardinality and union shape',sums)
if __name__=='__main__':assert __debug__;run()
