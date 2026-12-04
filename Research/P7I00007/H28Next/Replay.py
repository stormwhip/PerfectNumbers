"""Cold replay of exhaustive high-root splits; no discovery software or WSL."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Engine import *
from collections import Counter
import gzip

def verify():
 assert __debug__
 f=json.loads(gzip.decompress((H/'Partition.json.gz').read_bytes()));cb=load(H.parent/'HighNext/Prime.json');pock=cb['pock']|f['pock'];ecpp=cb['ecpp']|f['ecpp'];pool=load(H.parent/'HighNext/F28.json')['edges']+f['arcs'];states=f['states'];visited=set();opens={};assert s(P,28)%(Y*A)==0 and s(7,18)==419*P
 @cache
 def prime(n):
  if n<2**64:return prime64(n)
  if str(n) in ecpp:return certify_ecpp(n,ecpp[str(n)])
  fs=pock[str(n)];seen=set();F=1
  for q,m,a in fs:
   assert 1<q<n and q not in seen and m>=1 and prime(q);seen.add(q);F*=q**m
   assert pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
  return F*F>n and (n-1)%F==0
 def check(b,rows):
  ky=b+':'+','.join(f'{z}^{e}' for z,e in rows);st=prepare(b,rows)
  if st is None:return
  assert ky not in visited;visited.add(ky);K,idx,kind,*args=states[ky];es=[pool[j] for j in idx];C.validate_forest(C.State(list(f0+tuple(rows)),present=st[0],absent=tuple(z for z in st[1] if z!=19)),K,es,24,prime)
  assert all(z<Q for z in K) and all(c<Q for c,p in es);v,_,pr=price(st,K,es,True)
  if kind=='cut':assert v>B;return
  if kind=='mixed':
   from Mixed import test
   assert not test(b,rows,K,es)[0];return
  if kind=='open':assert v<=B;opens.setdefault(b,[]).append(rows);return
  assert kind=='axis';z,ls=args;assert z in K;rest=v//pr[z];ex=[];e=2
  while rest*z**e<=B:
   if prepare(b,rows+((z,e),)):ex.append(e)
   e+=2
  assert ls==ex
  for e in ls:check(b,rows+((z,e),))
 for b in branches:check(b,())
 assert set(states)==visited
 print('states',len(states),'edges',len({tuple(pool[i]) for row in states.values() for i in row[1]}))
 for b,leaves in opens.items():print(b,len(leaves),'A exponents',sorted({r[0][1] for r in leaves}),'open',[(r[0][1],r[-1]) for r in leaves])
 counts=Counter(r[2] for r in states.values());assert not opens and counts=={'axis':31,'cut':278,'mixed':3};print(dict(counts),'open',0)
 return opens
if __name__=='__main__':verify()
