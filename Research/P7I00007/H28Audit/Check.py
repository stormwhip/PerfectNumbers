"""Independent exact-integer h=28 cold verifier. No producer imports; only prime primitives."""
from pathlib import Path
from functools import cache
from fractions import Fraction
from hashlib import sha256
from math import prod,gcd,isqrt
from collections import Counter,defaultdict
import gzip,json,sys
H=Path(__file__).resolve().parent;D=H.parent;R=D.parent;sys.path.insert(0,str(R/'NightSevenForest/Release'));import PrimeCheck as PC
B=10**2400;P=4534166740403;root=((7,18),(P,28));support={'3':({3},{5,19}),'5':({5},{3,19}),'n':(set(),{3,5,19})}
def load(path):
 def unique(pairs):
  obj=dict(pairs);assert len(obj)==len(pairs);return obj
 raw=path.read_bytes();return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw,object_pairs_hook=unique)
@cache
def sigma(q,e):return (q**(e+1)-1)//(q-1)
def strip(z,rad):
 while (f:=gcd(z,rad))!=1:z//=f
 return z
def valuation(z,p):
 e=0
 while z%p==0:z//=p;e+=1
 return e

def window_theorem():
 # For h=28 no order/depth truncation is necessary: lift every primitive
 # root all the way through v=27 and reconstruct every underpriced base.
 fac=(2,13,19,15913,576791);assert prod(fac)==P-1 and all(PC.prime64(p) for p in fac) and PC.prime64(P)
 assert pow(2,P-1,P)==1 and all(pow(2,(P-1)//p,P)!=1 for p in fac)
 assert 3**5030<=B<3**5031 and P>5031
 orders={prod(x for j,x in enumerate(fac) if k>>j&1) for k in range(1,32)};orders={a for a in orders if a%2 and a<=5031};assert orders=={13,19,247}
 def possible_base(z):
  if z<3 or z%2==0 or z in (7,19,P):return False
  def not_composite(n):return n>=2 and all(n==a or pow(a,n-1,n)==1 for a in (2,3,5,7,11))
  b=isqrt(z);return not_composite(z) or (b*b==z and b%4==1 and not_composite(b))
 exceptions={}
 for o in orders:
  g=pow(2,(P-1)//o,P);rs=[pow(g,j,P) for j in range(1,o+1) if gcd(o,j)==1];m=1
  for v in range(1,28):
   m*=P
   if v>1:
    # Given order-o root r (mod m/P), r^P is the unique lift into m:
    # r^P == r mod P, (r^o)^P == 1 mod m by binomial expansion.
    rs=[pow(r,P,m) for r in rs]
   assert len(rs)==len(set(rs)) and all(0<r<m and pow(r,o,m)==1 for r in rs)
   tgt=m**12
   for r in rs:
    if r%2==0 or (r.bit_length()-1)*(o-1)>tgt.bit_length():continue
    w=r**(o-1)
    if w<tgt and possible_base(r):exceptions[r]=max(exceptions.get(r,1),Fraction(tgt,w))
 U=prod(exceptions.values(),start=Fraction(1));X=7**18*P**28;T=sigma(7,18)*sigma(P,28);d=T//gcd(T,X)
 assert sigma(7,18)==419*P and gcd(d,X)==1 and d==419*sigma(P,28) and P%4==3
 admissible=[]
 for i in range(28):
  q=max(5,2*P**i-1);powe=P**(27-i);a=1
  if X*q*powe**12*U.denominator>B*U.numerator:continue
  assert i>0 and q>419
  while X*d*q**a<=B:
   if X*q**a*powe**12*U.denominator<=B*U.numerator and T*q**(2*a)*powe<=2*B:admissible.append((i,a))
   a+=4
 assert admissible==[(i,1) for i in range(15,28)]
 ref=load(D/'Windows.json')['28'];assert sorted(exceptions)==ref['exception_bases'] and U==Fraction(ref['U_numerator'],ref['U_denominator']);return U

def registry(book):
 @cache
 def cert(p):
  assert type(p) is int and p>=2
  if p<2**64:return PC.prime64(p)
  key=str(p)
  if key in book['ecpp']:
   n=p
   for row in book['ecpp'][key]:assert row[0]==n;n=PC.level(*row)
   return PC.prime64(n)
  seen=set();known=1
  for q,e,a in book['pock'][key]:
   assert type(e) is int and e>=1 and 2<=q<p and q not in seen and cert(q);known*=q**e;seen.add(q)
   assert (p-1)%q==0 and pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1
  return (p-1)%known==0 and known*known>p
 return cert

@cache
def exterior(n,i):
 # If n=q*k then (k mod 4, k mod P^i)=(n mod 4,-n mod P^i).
 m=P**i;lower=2*m-1
 if n<lower:return True
 assert n%2==1
 k=(-n)%m
 for _ in range(4):
  if k%4==n%4:break
  k+=m
 else:raise AssertionError('CRT')
 assert k>0
 a=n//lower
 if k>a:return True
 if k+4*m<=a:return False
 return n%k!=0  # quotient congruences are automatic for an odd divisor k

def prefix(b,tail,i):
 fixed=dict(root+tail);pres,bans=support[b];assert len(fixed)==len(root+tail)
 X=prod(q**e for q,e in fixed.items());S=prod(sigma(q,e) for q,e in fixed.items());D0=S//gcd(S,X)
 qout=all(exterior(sigma(q,e),i) for q,e in tail);Q=2*P**i-1
 if gcd(D0,X)!=1 or S>2*X or gcd(S,prod(bans))!=1 or X*D0*(Q if qout else 1)>B:return None
 return (fixed,pres,bans,X,S,D0,qout)

def graph(state,rs,edges,cert,imin):
 fixed,pres,bans,X,S,d,_=state;roots=set(rs);owner=dict(edges);V=roots|set(owner);assert len(rs)==len(roots) and len(edges)==len(owner) and not roots&set(owner)
 assert all(cert(p) and 2<p<2*P**imin-1 and p not in fixed and p not in bans for p in V)
 assert all(d%p==0 or p in pres for p in roots) and all(d%p and p not in pres and z in V for p,z in edges)
 kids={p:[] for p in V}
 for p,z in edges:kids[z].append(p)
 todo=list(roots);seen=set()
 while todo:
  p=todo.pop();assert p not in seen;seen.add(p);todo.extend(kids[p])
 assert seen==V;return kids

def account(state,roots,ch,i,mode):
 fixed,pres,bans,X,S,d,reserve=state;Q=2*P**i-1;rad=prod(fixed)*d*prod(ch);guard=[p**(e+1)//gcd(S,p**(e+1)) for p,e in fixed.items()];banset=prod(bans);bare=(mode=='vertex')
 @cache
 def cell(p,lo):
  best=B+1;e=max(2,lo+(lo&1));w=p**e
  while w<best:
   s=sigma(p,e)
   if gcd(s,banset)==1 and all(s%k for k in guard):
    v=w
    for c in ch[p]:
     if s%c==0:v*=cell(c,valuation(s,c))
    if not bare:
     extra=strip(s,rad)
     if not reserve or exterior(extra,i):v*=extra
    best=min(best,v)
   w*=p*p;e+=2
  return best
 masses={p:cell(p,valuation(d,p)) for p in roots};rest=X if bare else X*strip(d,prod(roots))*(Q if reserve else 1)
 return rest,masses

def debit(U,tail,roots,kids,st,i):
 assert all(pow(p,247,P)!=1 for p in set(kids)|set(dict(tail)))
 base,vals=account(st,roots,kids,i,'vertex');return base*prod(vals.values())*(2*P**i-1)*P**(12*(27-i))*U.denominator>B*U.numerator

def main():
 assert __debug__;U=window_theorem();old=load(D/'HighNext/F28.json');part=load(D/'H28Next/Partition.json.gz');pb=load(D/'HighNext/Prime.json');prime=registry({k:pb[k]|part[k] for k in ('ecpp','pock')});arcs=old['edges']+part['arcs'];states=part['states'];vis=set();counts=Counter();mixed={};assert sigma(7,18)*13*6>2*7**18*9*5
 early=[]
 for i in range(15,19):
  # No support restriction: omit 3,5 bans, supports. Prefix itself doesn't
  # need the support to prove consistency. Only 19 is absent for this step.
  st=prefix('n',(),i);assert st is not None;st=(st[0],set(),{19},*st[3:]);roots=old['roots'];kids=graph(st,roots,old['edges'],prime,15);base,m=account(st,roots,kids,i,'ordinary');cuts=(debit(U,(),roots,kids,st,i),base*prod(m.values())>B);assert any(cuts);early.append(cuts)
 def walk(b,tail):
  key=b+':'+','.join(f'{q}^{e}' for q,e in tail);st=prefix(b,tail,19)
  if st is None:return
  assert key not in vis;vis.add(key);roots,ids,kind,*args=states[key];assert all(type(j) is int and 0<=j<len(arcs) for j in ids);kids=graph(st,roots,[arcs[j] for j in ids],prime,19);counts[kind]+=1
  base,m=account(st,roots,kids,19,'ordinary');total=base*prod(m.values())
  if kind=='cut':assert not args and total>B,key;return
  if kind=='mixed':
   assert not args;mix=[]
   for i in range(19,28):
    st2=prefix(b,tail,i)
    if st2 is None:mix.append('prefix');continue
    v,ms=account(st2,roots,kids,i,'ordinary');oc=v*prod(ms.values())>B;pc=debit(U,tail,roots,kids,st2,i);assert oc or pc,(key,i);mix.append('both' if oc and pc else 'ordinary' if oc else 'supply')
   mixed[key]=mix;return
  assert kind=='axis' and len(args)==2;q,listed=args;assert q in roots;rest=base*prod(v for p,v in m.items() if p!=q);e=2;legal=[]
  while q**e<=B//rest:
   if prefix(b,tail+((q,e),),19) is not None:legal.append(e)
   e+=2
  assert legal==listed,(key,legal,listed)
  for e in legal:walk(b,tail+((q,e),))
 for b in support:walk(b,())
 assert vis==set(states);assert counts=={'cut':278,'axis':31,'mixed':3};print(json.dumps(dict(h=28,proved=True,prior_windows=early,states=len(vis),counts=counts,mixed_i19_to_27=mixed,sha256={str(p.relative_to(D)):sha256(p.read_bytes()).hexdigest() for p in (D/'H28Next/Partition.json.gz',D/'HighNext/F28.json',D/'HighNext/Prime.json',D/'Windows.json')})))
if __name__=='__main__':main()
