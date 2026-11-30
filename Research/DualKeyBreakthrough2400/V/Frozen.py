"""Independent no-import domain reconstruction; historical leaf predicates inherited, not reproved."""
from pathlib import Path
from math import prod,lcm,isqrt
import json
R=Path(__file__).resolve().parents[2]; C=R/'Conserved2400'; B=10**2400
T=77192844961; Q={1:2270377793,4:369182413416614361459515514121,6:2894007317630785053815399944343291,16:2127431041,22:2127431041,24:2127431041}
def load(p):return json.loads(p.read_bytes())
def sig(p,e):return (p**(e+1)-1)//(p-1)
def domain(rows,p,bad):
 X=prod(r**e for r,e in rows);S=prod(sig(r,e) for r,e in rows);assert S%p==0
 d=S//(S&-S)
 for r,e in rows+[(p,0)]:
  while d%r==0:d//=r
 opts=[];k=0
 while X*d*p**(k+1)<=B:
  k+=1;P=rows+[(p,k)];U=X*p**k;F=S*sig(p,k);odd=F//(F&-F)
  if F>2*U or F%4==0 or any(e%2 and (e%4!=1 or r%4!=1) for r,e in P):continue
  if any(odd%r==0 for r in bad) or any(odd%r**(e+1)==0 for r,e in P):continue
  if lcm(U,odd)<=B:opts.append(k)
 return set(opts),k+1

def run():
 h=load(C/'OpenFrontier.json');K=h['KeyToShards'];S=h['ShardRemainders'];pairs={(tuple(k),s) for s,ks in S.items() for k in ks};assert pairs=={(tuple(map(int,k.split(','))),s) for k,ss in K.items() for s in ss};assert (3072-len(S),len(S),len(K),sum(len(x)==1 for x in S.values()),len(pairs))==(3037,35,44,27,48)
 assert prod([29,2801,4733,2127431041,T])==sig(7,34);fst,tail=domain([(7,34)],T,[19]);assert(len(fst),tail,max(fst))==(78,217,108)
 known={1:[110,112,114,116,118,120,122,124],16:[65,69,74,76,77,84,90,92,94,97,98,101,104,105,106],22:[54,65,69,74,76,77,84,86,90,92,93,94,97,98,100]}
 rest={};cnt=0
 for f,q in Q.items():
  assert f in fst;live,tail=domain([(7,34),(T,f)],q,[19]);cnt+=len(live)
  if f not in known:continue
  closed=set()
  packs=[known[f]]+[load(C/'E'/fn)[str(f)] for fn in ('Axis.json','Additional.json','CertifiedRest.json')]+([{1,4,8}] if f==22 else [])
  for pack in packs:
   z=set(map(int,pack));assert z<=live and not z&closed;closed.update(z)
  rest[f]=sorted(live-closed)
 assert cnt==321 and list(map(len,rest.values()))==[13,16,12];print('A',rest)
 fst,tail=domain([(31,268)],3229,[7,11,19]);assert len(fst)==76 and 102 in fst
 H={(i,j) for i in range(1,269) for j in range(1,102)};high=set(map(tuple,load(C/'D/High.json')['remain']));rv=set(map(tuple,load(C/'D/Reserved.json')['remain']));assert rv<high<H and (len(H),len(high),len(rv))==(27068,122,78);print('B',len(fst),tail,len(high-rv),len(rv)); print('frozen incidence',len(pairs),'A',K['7,34'],'B',K['31,268'])
 return rest,rv
if __name__=='__main__':assert __debug__;run()
