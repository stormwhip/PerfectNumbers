"""Stock Python replay. No discovery imports, factorers or case table needed."""
from pathlib import Path
from functools import cache
from math import prod,gcd
from collections import defaultdict,Counter
import json,sys,gzip
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'ProofTreeV22'));from BigPrime import prime64,certify_ecpp
assert __debug__;P=4534166740403;B=10**2400;X=7**18*P**30;D=419*sum(P**j for j in range(31));Q0=2*P**20-1;anchors={419,17878280079193}
def load(p):return json.loads(p.read_bytes())
def verify():
 assert sum(7**j for j in range(19))==419*P and prime64(P) and D%prod(anchors)==0 and gcd(D,X)==1 and gcd(D//prod(anchors),prod(anchors))==1
 assert sum(7**j for j in range(19))*13*31>2*7**18*3**2*5**2
 result={}
 for s,present,ban in [('0',set(),3*5*19),('3',{3},5*19),('5',{5},3*19)]:
  j=load(H/f'Tree-{s}.json');p0=load(H.parent/'HighNext/Prime.json');pock=p0['pock']|j['pock'];ecpp=p0['ecpp']|j['ecpp'];counts=Counter()
  @cache
  def prime(z):
   if z<2**64:assert prime64(z);counts['mr64']+=1
   elif str(z) in ecpp:assert certify_ecpp(z,ecpp[str(z)]);counts['ecpp']+=1
   else:
    ff=1;used=set()
    for p,e,a in pock[str(z)]:
     assert 1<p<z and p not in used and e>0;prime(p);used.add(p);ff*=p**e
     assert pow(a,z-1,z)==1 and gcd(z,pow(a,(z-1)//p,z)-1)==1
    assert (z-1)%ff==0 and ff*ff>z;counts['pocklington']+=1
  roots=sorted(anchors|present);nodes=list(roots);owned=set(roots);ch=defaultdict(list)
  for c,z in j['edges']:
   if z in owned and c not in owned and ban%c:
    assert c not in (2,7,P) and c<Q0 and D%c;owned.add(c);nodes.append(c);ch[z].append(c)
  for z in nodes:prime(z)
  A=D//prod(anchors);U=2*X*prod(nodes)*A;assert gcd(A,prod(nodes))==1;start=23 if s=='3' else 20;V=P**start;qs=2*V-1
  # Only need the weakest Euler prime lower bound, so no congruence-based extrapolation.
  prices={};tried=0
  for z in reversed(nodes):
   cap=10**780;e=0;v=1;sg=1;z2=z*z;vals={}
   while True:
    e+=2;v*=z2;sg=sg*z2+z+1
    if v>=cap:break
    tried+=1
    if gcd(sg,ban)==1 and sg%(7**19) and sg%(P**30):
     b=v
     for c in ch[z]:
      if sg%c==0:
       t=sg;l=0
       while t%c==0:t//=c;l+=1
       b*=prices[c].get(max(2,l+l%2),10**780)
     if b<cap:
      res=sg
      while (g:=gcd(res,U))>1:res//=g
      # q has exact multiplicity one. Remove a potential q before charging this output;
      # its quotient must have this least positive CRT representative.
      k=(-res)%V;k+=V*((res-k)*pow(V,-1,4)%4);k=k or 4*V
      if k>res//qs or (k+4*V>res//qs and res%k):b*=res
      else:b*=k
     vals[e]=min(b,cap)
   # suffix minima for every even input floor, with conservative cap for monotone tails
   best=cap;row={}
   for k in range(e-2,0,-2):
    best=min(best,vals.get(k,cap));row[k]=best
   prices[z]=row
  mass=prod(prices[z].get(2,10**780) for z in roots);v=X*A*qs*mass
  print(s,len(nodes),tried,len(str(v))-1,v>B,dict(counts),flush=True);result[s]=dict(minimum_i=start,vertices=len(nodes),tested=tried,lower_floor10=len(str(v))-1,closed=v>B,root_costs=[prices[z][2] for z in roots])
 return result
if __name__=='__main__':
 data=verify();p=H/'Final.json'
 if sys.argv[1:]==['--write']:p.write_text(json.dumps(data,indent=1)+'\n')
 else:assert not sys.argv[1:] and load(p)==data and all(x['closed'] for x in data.values())
