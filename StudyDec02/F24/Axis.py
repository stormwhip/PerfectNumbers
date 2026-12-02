"""Split the remaining child on largest named carried root; exact branch-local graft discovery."""
from Scout import *
import Scout as S
import sympy as sp
from concurrent.futures import ThreadPoolExecutor
import requests
cachefile=H/'FactorHints.json'; hints=json.loads(cachefile.read_bytes()) if cachefile.exists() else {}
def external(n):
 if str(n) in hints:return hints[str(n)]
 if len(str(n))>2600:return []
 try:
  r=requests.get('https://factordb.com/api',params={'query':str(n)},timeout=5).json(); vals=[int(q) for q,e in r['factors'] if 1<int(q)<n and n%int(q)==0]; hints[str(n)]=vals;return vals
 except (ValueError,KeyError,requests.RequestException):return []

def run():
 z=ROOT[-1];fs,tail=V.independent_dom(ROWS,z,(),()); prim=prepare();bank=set(S.prime_bank); extra={};record={};
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--online',action='store_true');p.add_argument('--low',type=int,default=2);p.add_argument('--high',type=int,default=36);a=p.parse_args()
 def get(n):
  return sorted(set(prim(n)).union(*(set(prim(q)) for q in hints.get(str(n),[]))))
 for k in reversed(fs):
  if not a.low<=k<=a.high:continue
  rows=ROWS+[(z,k)];st=C.State(rows);roots=sorted(set(ROOT)-{z}); n=V.sig(z,k); fs1=sp.factorint(n,limit=2500); blocks=[int(f) for f in fs1];
  if a.online:
   unresolved=[q for q in blocks if not sp.isprime(q)];list(ThreadPoolExecutor(8).map(external,unresolved))
  roots=sorted(set(roots).union(*(set(get(f)) for f in blocks))); roots=[q for q in roots if q not in st.rows and q not in st.bad and st.D%q==0]; edges={};best=0;initial=0
  for i in range(23):
   ff=C.Forest(st,roots,list(edges.items()),32,record=True);v,m=ff.lower();w=list(ff.witness(m));fl=len(str(v))-1
   if not i:initial=fl
   if v>best:best=v;cert=dict(method='forest',roots=roots,head=32,owners=list(edges.items()),floor=fl);lim=[(q,e,len(str(n))) for q,e,n in w]
   if v>V.B:break
   nums=[int(n) for q,e,n in w if n>1];
   if a.online:list(ThreadPoolExecutor(12).map(external,[n for n in nums if n not in bank and not sp.isprime(n) and str(n) not in hints]))
   add=sorted({(t,q) for q,e,n in w for t in get(int(n)) if t not in st.rows and t not in st.bad and t not in roots and t not in edges and st.D%t},reverse=True)
   if not add:break
   for t,q in add:edges.setdefault(t,q)
  print(k,initial,cert['floor'],len(roots),len(cert['owners']),flush=True);record[k]=dict(initial=initial,certificate=cert,limiting=lim);(H/f'Axis{a.low}_{a.high}.json').write_text(json.dumps(dict(pivot=z,domain=fs,tail=tail,records=record,pock=S.pock))+'\n');
  if a.online:cachefile.write_text(json.dumps(hints)+'\n')
if __name__=='__main__':run()
