"""No affordable odd order with fixed Euler: exact odd incoming to a non-exact receiver cannot be raised to even."""
from math import prod
from pathlib import Path
from functools import lru_cache
import sys,runpy,json,re,gzip
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];bound=10**2400;base=G['registry']();pack=D/'H6NoOrder.json.gz';make='--make' in sys.argv;rows={};chains={};sm=set();big=set();
if make:
 for f in W.glob('P[0-9a-f]?????????????.json'):chains.update(json.loads(f.read_bytes())['ecpp'])
 for f in W.glob('*.factors'):sm.update(map(int,f.read_text().split()))
 big.update(map(int,chains));ps=sorted(sm|big);keys=sorted(W.glob('KGe*.seed'));seen=set()
else:
 o=json.loads(gzip.decompress(pack.read_bytes()));rows=o['rows'];chains=o['ecpp']
from BigPrime import PrimeRegistry,prime64
@lru_cache(None)
def reg(p):return base(p) or (str(p) in chains and PrimeRegistry({str(p):chains[str(p)]})(p))
def validate(rr,r):
 assert __debug__ and len({p for p,e in rr})==len(rr) and all(reg(p) for p,e in rr) and reg(r) and all(e>0 for p,e in rr);assert list(rr[:3])==[(19,30),(G['T'],2),(G['Q'],6)] and sum(e%2 for p,e in rr)==1 and all(p%4==1 and e%4==1 for p,e in rr if e%2);assert r not in dict(rr)
 cap=bound//prod(p**e for p,e in rr);lim=cap.bit_length()+1;assert r>lim and not any((r-1)%d==0 for d in range(3,lim+1,2));s=prod((p**(e+1)-1)//(p-1) for p,e in rr);v=0
 while s%r==0:v+=1;s//=r
 assert v%2==1;return v,lim
if make:
 # Only frontier e!=1: lead already owns entire e1. Eliminate supersets of a proved ancestor.
 root=[(19,30),(G['T'],2),(G['Q'],6)];rrs={}
 for f in keys:
  if not re.fullmatch(r'KGe\d+x\d+(?:[TMZ]\d+)*',f.stem):continue
  rr=tuple(tuple(map(int,l.split()[1:])) for l in f.read_text().splitlines() if l.startswith('exact'))
  if len(rr)<5 or rr[:3]!=tuple(root) or rr[3][1]==1 or sum(e%2 for p,e in rr)!=1:continue
  rrs.setdefault(rr[:4],f'height{rr[3][1]}');rrs.setdefault(rr,f.stem)
 for rr,k in sorted(rrs.items(),key=lambda t:(len(t[0]),t[1])):
  if any(set(p).issubset(rr) for p in seen) or sum(e%2 for p,e in rr)!=1:continue
  v=prod((p**(e+1)-1)//(p-1) for p,e in rr);lim=(bound//prod(p**e for p,e in rr)).bit_length()+1;fix=dict(rr)
  for q in ps:
   if q<=lim or q in fix or v%q or any((q-1)%d==0 for d in range(3,lim+1,2)) or not reg(q):continue
   n=v;a=0
   while n%q==0:a+=1;n//=q
   if not a%2:continue
   a,lim=validate(rr,q);rows[k]={'exact':rr,'r':q,'v':a,'cap_length':lim};seen.add(rr);break
 ec={str(p):chains[str(p)] for c in rows.values() for p in [c['r'],*(p for p,e in c['exact'])] if str(p) in chains};pack.write_bytes(gzip.compress(json.dumps({'rows':rows,'ecpp':ec},separators=(',',':')).encode(),mtime=0))
for k,c in rows.items():assert validate([tuple(x) for x in c['exact']],c['r'])==(c['v'],c['cap_length'])
print(json.dumps({'status':'conditional exact exclusions','count':len(rows),'receivers':{k:str(c['r']) for k,c in rows.items()}},sort_keys=True))
