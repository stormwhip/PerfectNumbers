"""Final 29 branches. Extends explicit prime coverage to all small candidates or certificate sources before invoking graph bounds."""
import sys,json
from pathlib import Path
from math import prod
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parent));from DeepSieve import *
from Stripped import K,A,C

def main():
 PP=install(); data=json.loads((D/'Atlas29.json').read_text()); hi=data['T']; ps=primes(hi)[1:];PP.update(ps);G={int(k):v for k,v in data['edges'].items()}
 for key,(a,ds) in sorted(data['primes'].items(),key=lambda kv:int(kv[0])):
  n=int(key)
  if n in PP:continue
  t=n-1;assert pow(a,t,n)==1
  for d in ds:
   assert d in PP and t%d==0 and gcd(pow(a,(n-1)//d,n)-1,n)==1
   while t%d==0:t//=d
  assert t==1;PP.add(n)
 # Final 1163 route, the last prime lies just outside 64 bits.
 chain=[1163,1353733,19705316011,129433159704359422711,7];last=chain[-2]
 for n,a,ds in [(12369941,2,[2,5,11,59,953]),(last,6,[2,3,5,23,59,631,45259,12369941])]:
  u=n-1;assert pow(a,u,n)==1
  for d in ds:
   assert d in PP and u%d==0 and gcd(pow(a,(n-1)//d,n)-1,n)==1
   while u%d==0:u//=d
  assert u==1;PP.add(n)
 for x,y in zip(chain,chain[1:]):G[x]=y
 for x,y in G.items():
  assert x in PP and y in PP and (x*x+x+1)%y==0 and x not in {3,5,29,31,3229}
  rev[y].append(x)
 # Any possible new exceptional endpoint either lies amongst these explicit values OR cannot interrupt the graph and exceeds hi.
 L=sorted((set(ps)|set(G)|set(graph))-fixed-forbidden-{5,29}); assert possible(3,0)==possible(29,0)==possible(29,1)==1
 assert all(possible(p,0)==1 and (p%4!=1 or possible(p,1)==1) for p in L)
 lower=F0*J(5)*Q(30,29);f=forbidden|{p for p in ps if p not in fixed|{5,29} and lower*J(p)>2};b=ban_from(29,frozenset(f));b=b|fixed|{5,29};L0=[p for p in ps if p not in b]
 a=Q(3,2)*Q(31,30)*Q(3229,3228)*Q(29,28)*Q(hi+1,hi)*J(5);z=K*81*25*29;i=0
 assert gcd(A*C,3*5*29*prod(L0))==1
 # AC may already pay for some LARGE ordinary squares. Price those rows separately
 # using the independent small trial certificate below.
 # Remaining ordinary positions outside AC rank against L0 and use the full K budget.
 while True:
  p=L0[i] if i<len(L0) else hi+1
  if z*p*p>B:break
  a*=J(p);z*=p*p;i+=1
 # A division or a GCD with every <=10^8 prime is unnecessary here: all AC-internal
 # rows exceed hi by explicit gcd with the full prime table. Count them by joint
 # quadratic mass using X and this lower bound, instead of claiming they are disjoint.
 square_floor=1000000
 allp=primes(square_floor)[1:]
 assert all(A%p and C%p for p in allp)
 n=0
 while X*(square_floor+1)**(2*(n+1))<=B:n+=1
 a*=J(square_floor+1)**n
 assert a<Q(19999,10000) and a*Q(hi+1,hi)<2 # includes a second generic exception in the H=5 extension
 print('T',hi,'named',len(L),'allowed',len(L0),'smallest',L0[:15],'external rank',i,'internal rows bound',n,'upper',float(a)); print('cut',a<2)
 return a
if __name__=='__main__': main()
