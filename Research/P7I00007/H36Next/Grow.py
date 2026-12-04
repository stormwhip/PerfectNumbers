"""Optional factor discovery with read-only WSL bank. Only verified records affect conclusions."""
import sys,struct,mmap,json,gzip,hashlib,math,os
from pathlib import Path
from functools import cache
from sympy import isprime,factorint,primerange
from Core import *
from collections import defaultdict
root=Path('/home/storm/opn') if os.name!='nt' else Path(r'\\wsl.localhost\Ubuntu\home\storm\opn');idx=(root/'facts.idx').open('rb');dat=(root/'facts.dat').open('rb');ix=mmap.mmap(idx.fileno(),0,access=mmap.ACCESS_READ);entry=struct.Struct('<QQQI4x');mask=2**64-1
@cache
def bank(z,d):
 a=14695981039346656037;b=1099511628211^0x9e3779b97f4a7c15
 for c in f'{z} {d}'.encode():a=((a^c)*1099511628211)&mask;b=((b^c)*0xbf58476d1ce4e5b9)&mask;b^=b>>31
 lo=0;hi=len(ix)//32
 while lo<hi:
  mid=(lo+hi)//2
  if entry.unpack_from(ix,mid*32)[:2]<(a,b):lo=mid+1
  else:hi=mid
 out=[]
 while lo<len(ix)//32:
  h,j,p,k=entry.unpack_from(ix,lo*32)
  if (h,j)!=(a,b):break
  dat.seek(p);out+=list(map(int,dat.read(k).split()));lo+=1
 return out
pr=load(high/'Prime.json');base=R/'FlashOvernight2400/Keys7low';ec=pr['ecpp']|json.loads(gzip.decompress((base/'ecpp718.json.gz').read_bytes()))|load(base/'718/certs/Closed718_h8.json')['ecpp']
for sub in ('H42Next','H22Next'):
 f=H.parent/sub/'Book.json'
 if f.exists():
  v=load(f);ec.update(v.get('ecpp',{}));pr['pock'].update(v.get('pock',{}))
sp=sys.argv[1];loc=H/f'Tree-{sp}.json';j=load(loc) if loc.exists() else dict(edges=load(high/'F36.json')['edges'],pock={},ecpp={},seen=[]);pock=j['pock'];pr['pock'].update(pock);ec.update(j['ecpp']);edges=j['edges'];seen={tuple(r) for r in j['seen']};nms=set(roots0)|set([int(sp)] if sp!='0' else [])|{c for c,z in edges};ex=tuple((int(p),int(k)) for p,k in zip(sys.argv[2::2],sys.argv[3::2]));visited=set();ps=list(primerange(3,15000))
@cache
def prime(n):
 if n<2**64:return bool(isprime(n))
 st=str(n)
 if st in ec:j['ecpp'][st]=ec[st];return True
 if st in pr['pock']:
  j['pock'][st]=pr['pock'][st];return all(prime(q) for q,e,a in j['pock'][st])
 if not isprime(n):return False
 ff=R/'NightOrder/ECPP'/(hashlib.sha256(st.encode()).hexdigest()[:24]+'.json.gz')
 if ff.exists():j['ecpp'][st]=json.loads(gzip.decompress(ff.read_bytes()));return True
 if n.bit_length()>700:return False
 fs=factorint(n-1,limit=1500);ps0=[(int(p),int(k)) for p,k in fs.items() if prime(int(p))];F=prod(p**k for p,k in ps0)
 if F*F<=n:return False
 rows=[]
 for p,k in ps0:
  for a in range(2,50):
   if pow(a,n-1,n)==1 and gcd(n,pow(a,(n-1)//p,n)-1)==1:break
  else:return False
  rows.append([p,k,a])
 j['pock'][st]=rows;return True
@cache
def factors(z,e):
 s=sig(z,e);f={c for d in range(2,e+2) if (e+1)%d==0 for c in bank(z,d) if c>1 and s%c==0};f.update(p for p in ps if s%p==0);r=s
 for q in sorted(f):
  while r%q==0:r//=q
 if r>1:
  if prime(r):f.add(r)
  elif r.bit_length()<900:f.update(map(int,factorint(r,limit=1000)))
 return [c for c in sorted(f,reverse=True) if c not in (2,7,19,P) and c<Q0 and prime(c)]
for p,k in ex:
 for c in factors(p,k):
  if c not in nms:j.setdefault('extra',[]).append(c);nms.add(c)
for it in range(320):
 val,ks=run(j,sp,27,ex,True);work=sorted(set(ks)-seen,key=lambda ze:ze[0].bit_length());print(sp,it,len(edges),len(str(val))-1,len(work),'root arg',[(z,e) for z,e in ks if z in roots0],flush=True)
 j['seen']=sorted(seen);loc.write_text(json.dumps(j,separators=(',',':'))+'\n')
 if not work or val>B:break
 for z,e in work:
  seen.add((z,e))
  for c in factors(z,e):
   if c not in nms and D%c:edges.append([c,z]);nms.add(c)
