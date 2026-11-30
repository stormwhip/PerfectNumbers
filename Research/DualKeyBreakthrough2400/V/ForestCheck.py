"""Recompute A donor costs by simultaneous pair DP (Euler capacity 0/1), independent of node/lower/split; donor edges and authentication via author loader."""
from pathlib import Path
from functools import cache
from fractions import Fraction
from math import prod,gcd
from itertools import product
import sys,json
A=Path(__file__).resolve().parents[1]/'A';sys.path.insert(0,str(A));from Forest import Donor,load,B
@cache
def sigma(p,h):return (p**(h+1)-1)//(p-1)
@cache
def av(p,h):return Fraction(sigma(p,h),p**h)
def build(g):
 @cache
 def free(n):
  while (k:=gcd(n,g.pool))>1:n//=k
  return n
 def combine(rows):
  a=b=1
  for c,d in rows:a,b=a*c,min(b*c,a*d)
  return a,b
 @cache
 def dp(p,k,ban):
  best=[B+1,B+1]
  for i in [0,1]:
   if i and p%4!=1:continue
   step=(2,4)[i];first=k+(i-k)%step
   a=first
   for _ in range(g.head):
    power=p**a
    if power>=(best[1] if i else max(best)):break
    y=sigma(p,a)//(1+i)
    if y%ban and gcd(y,ban)==1:
     kids=[]
     for q in g.kids[p]:
      n=y;e=0
      while n%q==0:n//=q;e+=1
      if e:kids.append(dp(q,e,ban))
     c,d=combine(kids);mass=power*free(y)
     if not i:best[0]=min(best[0],mass*c)
     best[1]=min(best[1],mass*(c if i else d))
    a+=step
   best[1]=min(best[1],p**a)
   if not i:best[0]=min(best[0],p**a)
  return tuple(best)
 def over(tag,present,missing):
  pk,st,roots=g.state[tag];R=dict(roots);R.update({r:1 for r in present});v0=prod(av(p,e) for p,e in pk);v=v0*prod(av(p,2*((e+1)//2)) for p,e in R.items());ib=v if st.fixed_euler else min([v]+[v/av(p,2*((e+1)//2))*av(p,e+(1-e)%4) for p,e in R.items() if p%4==1]);
  if ib>2:return True
  bad=prod(set(missing)|{19}|{p for p in (3,5,11,13,17,23,29,31) if p not in R and p not in st.rows and ib*av(p,1)>2}); ab=combine([dp(p,e,bad) for p,e in R.items()]);return st.X*free(st.S)*ab[0 if st.fixed_euler else 1]>B
 def check(tag):
  if over(tag,(),()):return True
  pk,s,roots=g.state[tag];u=sorted(set((3,5,11,13))&g.rs-set(roots)-set(s.rows));return all(over(tag,[p for p,k in zip(u,bits) if k],[p for p,k in zip(u,bits) if not k]) for bits in product([0,1],repeat=len(u)))
 return check
if __name__=='__main__':
 old=json.loads((A/'Rows.json').read_bytes());new=json.loads((A/'ForestRows.json').read_bytes());rec=load();size=28
 if '--boost' in sys.argv:
  import Boost, Forest;Forest.P=sorted(set(Forest.P)|Boost.extra());old=new;new=json.loads((A/'BoostRows.json').read_bytes());rec={k:v for k,v in rec.items() if k in old or int(k.split(',')[-1]) in old[k.rsplit(',',1)[0]]['remain']};size=64
 if '--third' in sys.argv:
  import Boost,Forest,Boost2;Forest.P=sorted(set(Forest.P)|Boost.extra()|set.union(*(Boost2.primefile(x) for x in json.loads((A/'Boost2.json').read_bytes())['batch']['certs'])));old=json.loads((A/'BoostRows.json').read_bytes());rec={k:v for k,v in rec.items() if k.count(',')==2 and int(k.split(',')[-1]) in old[k.rsplit(',',1)[0]]['remain']};size=72;ck=build(Donor(rec,head=size));w=json.loads((A/'Boost2.json').read_bytes())['batch']['excluded'];assert len(w)==len(set(w)) and set(w)<=set(rec);assert all(ck(k) for k in w);print('independent third packet:',len(w),'of',len(rec));sys.exit()
 g=Donor(rec,head=size);ck=build(g);n=0;assert set(old)==set(new)
 for tag,row in old.items():
  diff=set(row['remain'])-set(new[tag]['remain']);assert not new[tag]['whole_direct'];
  for j in diff:assert ck(f'{tag},{j}')
  n+=len(diff)
 print('independent simultaneous donor cost on every new strict reject:',n)
