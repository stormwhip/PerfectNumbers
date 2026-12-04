"""h46 joint donor/forest certificate. Python -I -S -B Replay.py [--write]."""
from pathlib import Path
from functools import cache
from math import gcd,prod
import json,sys
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'ProofTreeV22'))
from BigPrime import prime64,certify_ecpp
P=4534166740403;T=48658061674967;A0=(P**47-1)//(P-1);A=A0//T;X=7**18*P**46;B=10**2400;roots=(419,T)

def iroot(n,k):
 lo=0;hi=1<<((n.bit_length()+k-1)//k)
 while hi-lo>1:
  m=(lo+hi)//2
  if m**k<=n:lo=m
  else:hi=m
 return hi if hi**k<=n else lo

def forest():
 j=json.loads((H/'Book46.json').read_bytes());reg=json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']|json.loads((R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json').read_bytes())['ecpp']
 @cache
 def prime(n):
  if n<2**64:return prime64(n)
  if str(n) in reg:return certify_ecpp(n,reg[str(n)])
  F=1;seen=set()
  for p,e,a in j['pock'][str(n)]:
   assert p not in seen and 1<p<n and e>0 and prime(p);seen.add(p);F*=p**e
   assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1
  return F*F>n and (n-1)%F==0
 nodes=set(roots);ch={}
 for c,z in j['edges']:
  assert c not in nodes and z in nodes;nodes.add(c);ch.setdefault(z,[]).append(c)
 assert prime(P) and all(prime(z) and z not in (2,7,19,P) and A%z and pow(z,247,P)!=1 and z<2*P**37-1 for z in nodes)
 @cache
 def mass(z):
  b=B+1;e=2
  while (v:=z**e)<b:
   s=(z*v-1)//(z-1)
   if s%19!=0:b=min(b,v*prod(mass(c) for c in ch.get(z,[]) if s%c==0))
   e+=2
  return b
 return nodes,[mass(z) for z in roots]

def reps(o,u):
 m=P**u;a=pow(2,(P-1)//o,P);a=pow(a,P**(u-1),m)
 assert pow(a,o,m)==1 and all(pow(a,o//p,m)!=1 for p in (13,19) if o%p==0)
 return [pow(a,k,m) for k in range(1,o) if gcd(o,k)==1]

def replay():
 assert __debug__ and T*A==A0 and gcd(A0,419)==gcd(A,T)==1 and (7**19-1)//6==419*P
 assert P-1==2*13*19*15913*576791 and all(prime64(n) and pow(2,(P-1)//n,P)!=1 for n in [2,13,19,15913,576791]) and 3**5031>B and P>5031
 # Every order-47 divisor of A is 1 mod 94; the exceptional 47 itself is absent.
 assert A%47!=0 and gcd(A,P-1)==1
 L=10**7+1;assert all(A%(94*k+1) for k in range(1,(L-2)//94+1))
 # Exact weight 12 for remaining ordinary P-supply through depth eight.
 for o in (13,19,247):
  for u in range(1,9):
   m=P**u;xs=reps(o,u);assert len(set(xs))==len(xs) and all(0<x<m and pow(x,o,m)==1 for x in xs)
   for z in xs:
    assert z%2==0 or z in (7,19) or z**(o-1)>=P**(12*u) or any(z!=a and pow(a,z-1,z)!=1 for a in [2,3,5,7,11])
 nodes,ms=forest();M=prod(ms);out=[]
 for i in range(37,46):
  V=P**i;Q=2*V-1;nchecks=0
  # If r is named, X*A*q*r^g divides N. Enumerate every possible even g.
  # k=sigma/q, k=-sigma mod V, strictly less than V; no candidate survives.
  for z in nodes:
   cap=B//(X*A*Q);v=z*z
   while v<=cap:
    s=(z*v-1)//(z-1)
    if s>=Q:
     assert s<Q*V
     k=(-s)%V;assert k==0 or s%k or s//k<Q or (s//k)%4!=1 or (s//k+1)%V
     nchecks+=1
    v*=z*z
  entries=[]
  for u in range(46-i):
   t=45-i-u
   # q*P^u | sigma(r^g); all OTHER P-suppliers disjoint from paid forest + r.
   D=2*X*M*Q**2*P**(u+12*t);ovnum=2*X*M*Q**2*A*P**u;ovden=3*B
   if X*M*Q*P**(12*(45-i))>B or D>3*B or X*M*Q*A>B:typ='closed';range_d=None
   elif ovnum<=ovden:typ='unrestricted';range_d=None
   else:
    # r must divide A and r^min(d,g)>ov. If d=1 then unpaid r with g>=2.
    mind=2 if X*M*Q*A*ovnum> B*ovden else 1
    if u:
     # r divides A; exact order of r at P divides g+1 and is 13,19 or 247.
     # stop only if finite CRT search eliminates ALL (g,d). The intervals below
     # are necessary bounds; for >20000 progression points, retain the cell.
     hits=[];num=0
     for o in (13,19,247):
      um=P**u;mod=94*um;cs=[z+um*((1-z)*pow(um,-1,94)%94) for z in reps(o,u)]
      for g in range(o-1,5032,2*o):
       vmax=B//(X*M*Q*P**(12*t))
       if L**g>vmax:break
       gl=max(L,iroot(2*Q*P**u//3,g)+1);gh=iroot(vmax,g)
       if gl>gh:continue
       for d in range(mind,1+A.bit_length()//(L.bit_length()-1)):
        if L**d>A:break
        lo=max(gl,iroot(ovnum//ovden,min(g,d))+1);hi=min(gh,iroot(A,d));
        if g>d:hi=min(hi,iroot(B//(X*M*Q*A),g-d))
        if lo>hi:continue
        cand=[lo+(z-lo)%mod for z in cs];ct=sum(max(0,1+(hi-x)//mod) for x in cand)
        if ct>20000:hits.append([o,g,d]);continue
        num+=ct
        if any(A%x==0 for v in cand for x in range(v,hi+1,mod)):hits.append([o,g,d])
     typ='overlap' if hits else 'closed-crt';range_d={'min':mind,'unresolved':hits,'tested':num}
    else:typ='overlap';range_d={'min':mind}
   entries.append([u,typ,range_d]);
  out.append(dict(i=i,named_tests=nchecks,cases=entries));print(i,[(u,k) for u,k,d in entries],flush=True)
 return dict(named_count=len(nodes),named_masses=ms,windows=out)
if __name__=='__main__':
 d=replay();path=H/'Cases46.json'
 if sys.argv[1:]==['--write']:path.write_text(json.dumps(d,separators=(',',':'))+'\n')
 else:assert not sys.argv[1:] and d==json.loads(path.read_bytes())
