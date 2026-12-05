"""Replay typed x2 subdomains. Mandatory ordinary/Euler minima respect 5,7 absences."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6X2Child import *
from Close22 import abundant

def state():
 z=json.loads((HERE/'R6X2Deep.json').read_bytes());K.EXBOOK.update({int(k):v for k,v in z['book'].items()});r,a,h,g=boot();h=tuple(sorted(set(h)|set(z['primes'])|{99983353,7633301968051,657182223229423,1813015621069,119101,136991,1071920517221,432136460538667,689921,350677}));assert all(O.owner_registry()(q) for q in h);return r,a,h,g

def cheap(w,t,h):
 p,e=t[-2:];bad=gcd(R.C.sigma(p,e),35)
 if bad>1:return dict(scope=t,closed=True,why='banned',factor=bad)
 X,out,D=E.state(w);reg=O.owner_registry();ns=tuple(q for q in h if D%q==0);ns=sorted(set(ns)|{q for q in O.primes(3000) if D%q==0});assert all(reg(q) for q in ns)
 ordinary={};special={};has=any(e%2 for e in w.values());B=10**2400
 for q in ns:
  c=R.C.valuation(D,q);found={}
  for j in range(c,(B//X).bit_length()+1):
   if X*D*q**(j-c)>B:break
   if j%2 and (has or q%4!=1 or j%4!=1):continue
   if j%2 in found:continue
   sig=R.C.sigma(q,j)
   if gcd(sig,35)>1:continue
   if any(R.C.valuation(sig,u)+R.C.valuation(out,u)>v for u,v in w.items()):continue
   found[j%2]=q**(j-c)
   if 0 in found and (1 in found or has or q%4!=1):break
  ordinary[q]=found.get(0);special[q]=found.get(1)
 def floor(qeu):
  z=[special[q] if q==qeu else ordinary[q] for q in ns];return X*D*prod(z) if None not in z else B+1
 costs=[floor(None)]+[floor(q) for q in ns if special[q]]
 if min(costs)>B:return dict(scope=t,closed=True,why='ban-aware mandatory product',owner_count=len(ns))
 return None
# Each selector is required to divide D, have v=1 and be prime via exact_split.
J10=1545709630334635258459952402560484248258339353572784281;J12=8150882014113963386310214528716642095724182694927304157938067
J14=181920076612997932070793501693020014775452906829437110727560271
P13b=62444278463287892168760061574751474728225700243104109487;P11b=87092353596324298951015836925673768257183
Q72=361432111790898588332249304977301659869282621
Q11b=15064733107607328016622617871461386742358055298918151199881596101016810541827
PATH={(13,2):P7,(13,2,2):Q7,(12,2):P13b,(24,1):Q5,(20,2):Q7,(20,2,2):Q72,(14,2):P5,(14,8):P5,(10,1):P11b,(10,2):P11b,(10,1,2):Q11b,(10,2,2):Q11b,(10,1,4):QE,(28,22):3545984046335749}

def check(e,sub=None):
 r,a,h,g=state();assert e in a['open'];r[P]=e;s=S+[P,e];first=max(q for d,qs in g.items() if (e+1)%d==0 for q in qs)
 def walk(w,t,path):
  v=cheap(w,t,h)
  if v:return v
  q=first if len(path)==1 else PATH.get(path)
  if q is None:return leaf(w,t,h)
  d=exact_split(w,q,E.split(w,q));ls=[]
  for j in d['spectrum']:
   if sub and len(path)==1 and j not in sub:continue
   v=walk({**w,q:j},t+[q,j],path+(j,));ls.append(v);print(path+(j,),v['closed'],file=sys.stderr,flush=True)
  return dict(scope=t,split=d,leaves=ls,closed=len(ls)==len(d['spectrum']) and all(v['closed'] for v in ls))
 return walk(r,s,(e,))
if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]),set(map(int,sys.argv[2:])))))
