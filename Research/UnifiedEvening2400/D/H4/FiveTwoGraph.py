"""H=5 Euler5^1, 3^2: use atlas edge constraints and parity to pay for one generic high interruption."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from DeepSieve import *
from Stripped import K,A,C
from math import prod

def install29():
 PP=install();d=json.loads((D/'Atlas29.json').read_text());T=d['T'];ps=primes(T)[1:];PP.update(ps)
 for key,(a,ds) in sorted(d['primes'].items(),key=lambda kv:int(kv[0])):
  n=int(key)
  if n in PP:continue
  u=n-1;assert pow(a,u,n)==1
  for f in ds:
   assert f in PP and u%f==0 and gcd(pow(a,(n-1)//f,n)-1,n)==1
   while u%f==0:u//=f
  assert u==1;PP.add(n)
 for key,y in d['edges'].items():
  x=int(key);assert x in PP and y in PP and (x*x+x+1)%y==0
  if y not in graph.get(x,[]):rev[y].append(x);graph.setdefault(x,[]).append(y)
 return T,ps

def main():
 hi,ps=install29();V=(set(ps)|set(graph))-fixed-forbidden-{5,13,61};assert all(possible(p,0)==1 for p in V|{13,61}); ls=[]
 # This proof ensures one free high is outside V. Handle at most one more explicit high w besides b=13 or61.
 # If the other free high is also generic, mark w=0. Include mandatory q=5, prohibit it as a source.
 prev=__import__('SlotFive');old=prev.bas;prev.bas*=Q(15001,15000); pairs=dict(prev.run());prev.bas=old
 for b,pp in pairs.items():
  named={w for w,y in pp if w};genY=[y for w,y in pp if not w]; named.add(0) # if both extra high generic, y is named and may force a named target; this only enlarges.
  if genY: named.update({631,990151});
  # Some nominally generic 15000 labels may be in V; if 2nd high generic for SlotFive but named here, use forced y children.
  # For b=13 and w=0, y∈{43,1723}: y forces positive child 631 or 990151. This cannot equal the 330000-generic high if the child has a parity receipt.
  assert set(genY)<= {43,1723} and all(possible(x,0)==1 for x in (631,990151))
  I0=Q(13,9)*Q(6,5)*Q(31,30)*Q(3229,3228)*Q(hi+1,hi);L=[]
  baseforb=forbidden|{p for p in ps if p not in {3,5,13,31,3229} and Q(13,9)*Q(6,5)*Q(32,31)*J(13)*J(p)>2}
  for w in sorted(named):
   if w and w in baseforb:continue
   if w==b:continue
   stop={b,w,5};Bset=set(baseforb|{5});Bset.discard(5) # stop 5 out; 5 itself is allowed Euler
   todo=deque(Bset)
   while todo:
    for t in rev[todo.popleft()]:
     if t not in stop and t not in Bset:Bset.add(t);todo.append(t)
   if 13 in Bset or b in Bset or w in Bset:continue
   exclusions=Bset|fixed|{w,b,5}; cand=[p for p in ps if p not in exclusions];a=I0*Q(b,b-1)*(Q(w,w-1) if w else Q(hi+1,hi));z=X*45*b**4;idx=0
   while True:
    p=cand[idx] if idx<len(cand) else hi+1
    if z*p*p>B:break
    z*=p*p;a*=J(p);idx+=1
   if a>=2:L.append((w,float(a)))
  print('b',b,'single named candidates',len(L),L[:100]);ls.append((b,L))
 return ls
if __name__=='__main__':main()
