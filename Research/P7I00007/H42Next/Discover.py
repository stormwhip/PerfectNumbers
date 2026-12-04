"""Optional online factor hints; arithmetic verifier is offline. Uses FactorDB query endpoint."""
from pathlib import Path
from threading import Lock
from concurrent.futures import ThreadPoolExecutor
import sys,json,math,requests,time
from functools import cache
from sympy import factorint,isprime
H=Path(__file__).resolve().parent;hi=H.parent/'HighNext';R=H.parents[1];sys.path.insert(0,str(hi));import Split as S
T=864044859804315043;P=S.P;X=7**18*P**42;B=S.B;fj=json.loads((hi/'F42.json').read_bytes());hintbase=json.loads((hi/'Hints.json').read_bytes());pm=json.loads((hi/'Prime.json').read_bytes());reg=pm['ecpp'];pock=pm['pock']|hintbase['pock'];memo=dict(hintbase['memo']);attempt=set();guard=Lock();jar=H/'Book.json';fb={};factorfile=H/'FactorHints.json'
if factorfile.is_file():fb=json.loads(factorfile.read_bytes())
if jar.is_file():
 j=json.loads(jar.read_bytes());pock.update(j['pock']);memo.update(j['memo']);attempt=set(j['attempt'])
@cache
def lookup(n):
 if str(n) in fb:return fb[str(n)]
 try:
  d=requests.get('https://factordb.com/api',params={'query':str(n)},timeout=12).json();fs=[int(a) for a,b in d['factors'] if int(a)>1 and n%int(a)==0]
 except Exception:return []
 fb[str(n)]=fs;return fs
@cache
def proof(n):
 if n<2**64:return bool(isprime(n))
 if str(n) in reg or str(n) in pock:return True
 if n.bit_length()>2500 or not isprime(n):return False
 t=n-1;qs={}
 for stage in (0,1):
  for q in (lookup(t) if stage==0 else map(int,factorint(t,limit=10000))):
   if t%q==0 and proof(q):
    e=0
    while t%q==0:t//=q;e+=1
    qs[q]=e
  if math.prod(q**e for q,e in qs.items())**2>n:break
  if t==1:break
 if math.prod(q**e for q,e in qs.items())**2<=n:return False
 rows=[]
 for q,e in sorted(qs.items()):
  for a in range(2,200):
   if pow(a,n-1,n)==1 and math.gcd(pow(a,(n-1)//q,n)-1,n)==1:break
  else:return False
  rows.append([q,e,a])
 pock[str(n)]=rows;return True

def enrich(ze):
 z,e=ze;k=f'{z} {e}'
 if k in attempt:return
 attempt.add(k);s=(z**(e+1)-1)//(z-1);known=set(memo.get(k,[]));r=s
 for c in known:
  while r%c==0:r//=c
 for t in set([s,r]):
  if t<=1:continue
  for q in lookup(t):
   if q>1 and s%q==0 and proof(q):known.add(q)
 memo[k]=sorted(known)

def save():
 jar.write_text(json.dumps(dict(pock=pock,memo=memo,attempt=sorted(attempt)),separators=(',',':'))+'\n');factorfile.write_text(json.dumps(fb,separators=(',',':'))+'\n')
if __name__=='__main__':
 pool=ThreadPoolExecutor(max_workers=12);ks=[2,4,6,10,12];list(pool.map(enrich,[(T,k) for k in ks]));save()
 for it in range(70):
  todo=set();scores=[]
  for k in ks:
   m,st=S.calc(fj,35,{T:k},memo);scores.append((k,round(math.log10(m),1)))
   if not st or m>B:continue
   roots,n,fn,ch=st
   def visit(z):
    e,cs=fn(z)[1];todo.add((z,e));[visit(c) for c in cs]
   for z in roots:visit(z)
  todo=[(z,e) for z,e in todo if f'{z} {e}' not in attempt];print(it,len(todo),scores,flush=True)
  if not todo:break
  list(pool.map(enrich,todo));save()
