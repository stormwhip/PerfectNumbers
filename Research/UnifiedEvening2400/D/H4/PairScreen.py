"""Exact two-interruption classifier; run with Python -I -S -B. Python int bitsets parallelize Euler coordinates."""
from pathlib import Path
import sys
if not __debug__:raise RuntimeError('must not disable assertions')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));from Verify import *
from functools import lru_cache
from collections import Counter
from math import prod
import gzip,hashlib
outdir=Path(__file__).resolve().parent
U=sorted((set(graph)|sm)-fixed-forbidden); qs=[0]+[x for x in U if x%4==1]; rs=[0]+U; iq={q:i for i,q in enumerate(qs)}; allq=(1<<len(qs))-1
# q+1 divisible by an odd graph node is tested through a union of precomputed masks.
qb={x:sum(1<<i for i,q in enumerate(qs) if i and (q+1)%x==0) for x in {*graph,*forbidden} if x<=max(qs)+1}
SM=[x for x in small if x not in fixed|forbidden]; slots=0
while X*(T+1)**(2*(slots+1))<=B:slots+=1
# Rational binomial certificate for weights: 1+w/M <= exp(w/M); exp(6931/10000)<2.
# log(1+u)<=u; weight is upward rounding of M times (J-1) or (Imax-1).
M=1000000; thresh=693100; common=(M+1)//2 # do not use 1/2 for log(3/2): too loose
# More economical: price fixed bases and all large ordinary-square rows in the threshold directly.
const=Q(3,2)*Q(31,30)*Q(3229,3228)*Q(T+1,T)**slots
# Tighter dyadic logarithm price: verify (1+1/M)^w >= F using an exact truncated binomial lower bound to price every factor.
# For evaluating 2 against the aggregate threshold, certify upper power via repeated squaring ceilings.
D=10**18
def pwupper(w):
 a=(D+D//M);z=D
 while w:
  if w&1:z=(z*a+D-1)//D
  a=(a*a+D-1)//D;w//=2
 return Q(z,D)
def certifyweight(f):
 w=(f.numerator*M)//f.denominator-M+2
 # binary-search smallest w with sum_{k=0..7} binomial(w,k)/M^k >= f.
 lo=0;hi=w
 def ok(w):
  a=1;v=M**7
  for k in range(1,8):
   a=a*(w-k+1)//k;v+=a*M**(7-k)
  return v*f.denominator>=M**7*f.numerator
 assert ok(hi)
 while lo+1<hi:
  m=(lo+hi)//2
  if ok(m):hi=m
  else:lo=m
 return hi
lo=0;hi=M
while lo+1<hi:
 m=(lo+hi)//2
 if const*pwupper(m)<2:lo=m
 else:hi=m
cut=lo
W={x:certifyweight(Q(x*x+x+1,x*x)) for x in SM}; L=sum(W.values());W0=certifyweight(Q(T+1,T));WH={x:certifyweight(Q(x,x-1)) for x in U};WH[0]=W0
# Each forbidden set bit means: every actual square path forces this node out, for this q and the row's fixed r.
def bvec(r):
 masks=dict.fromkeys(forbidden,allq); queue=deque(forbidden)
 while queue:
  y=queue.popleft();v=masks[y]
  for x in rev[y]:
   if x==r:continue
   old=masks.get(x,0);a=v & ~old
   if x in iq:a&=~(1<<iq[x])
   if a:masks[x]=old|a;queue.append(x)
 return masks

def add(bits,v,w):
 k=0
 while w:
  if w&1:
   c=v;j=k
   if j>len(bits):bits.extend([0]*(j-len(bits)))
   while c:
    if j==len(bits):bits.append(c);break
    c,bits[j]=bits[j]&c,bits[j]^c;j+=1
  k+=1;w//=2

def ge(bits,c):
 gt=0;eq=allq
 for i in reversed(range(max(c.bit_length(),len(bits)))):
  a=bits[i] if i<len(bits) else 0
  if c>>i&1:eq&=a
  else:gt|=eq&a;eq&=~a
 return gt|eq
qextras=[]
for i,q in enumerate(qs):add(qextras,1<<i,WH[q]-(W.get(q,0)))
# For banned sets that are all (or zero), count scalars without involving thousands of bits.
def solve(r):
 b=bvec(r);notq=1<<iq[r] if r in iq and r else 0;tot=WH[r]-W.get(r,0);bits=qextras.copy()
 for x,w in W.items():
  a=allq ^ b.get(x,0)
  if a==allq:tot+=w
  elif a:add(bits,a,w)
 for x,mask in b.items():notq|=mask&qb.get(x,0)
 return (allq&~notq) & (allq if cut+1<=tot else ge(bits,cut+1-tot))

def main():
 stat=Counter(); h=hashlib.sha256();dest=outdir/'PairMasks.gz';nbytes=(len(qs)+7)//8
 with dest.open('wb') as fd,gzip.GzipFile(filename='',fileobj=fd,mode='wb',mtime=0) as z:
  for r in rs:
   m=solve(r);line=m.to_bytes(nbytes,'little');h.update(line);z.write(line);stat['pairs']+=m.bit_count();stat['rows']+=bool(m);stat['q_generic']+=bool(m&1)
   if not r:stat['r_generic']=m.bit_count()
 print('R,Q,total',len(rs),len(qs),len(rs)*len(qs),'cut',cut,'skip only if <=cut',dict(stat),'sha256(raw)',h.hexdigest())
if __name__=='__main__':main()
