"""Fully exact stronger forest and named-odd complement on 10 firsts; verify only reached small activated labels and prefix; skip large labels unless authenticated. Standalone admission."""
import sys,json,time,gzip
from pathlib import Path
from collections import defaultdict
from functools import cache
from math import gcd,prod,isqrt
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Arithmetic import B,S,val,prime,RT,hs,HIST
from Root31Subrows import rough,candidates,scale
from Root31Forest import Index,strip,W,R
from Root31Leaves import classify
BAD=(7,11,19)
class Ledger:
 def __init__(self,h,hd,auth):
  d=json.loads((W/f'Best{172 if h==192 else h}.json').read_bytes());P=d['owners'];self.nodes={q for q,p in P if q<2**64 and prime(q)}|set(d['roots'])|set(rough(h)[2])|{3,5,13,17,23,29,37,41,43};self.nodes-={31,331};self.ix=Index(self.nodes);self.kids=defaultdict(list);self.r=max(rough(h)[2]);self.h=h;self.hd=hd;self.C={q:i for i,q in enumerate(self.nodes)};self.memo={};
  for q,p in P:
   if q in self.nodes and p in self.nodes:self.kids[p].append(q)
  self.gens=0
 @cache
 def desc(self,p):return sum((1<<self.C[q])|self.desc(q) for q in self.kids[p])
 @cache
 def sigma(self,p,e):return S(p,e)//(1+e%2)
 @cache
 def info(self,p,e):
  y=self.sigma(p,e);ch=[(q,val(y,q)) for q in self.kids[p] if y%q==0];a=self.ix.outside(y);a=strip(a,31*331);return y,ch,a
 @cache
 def node(self,p,c,mode,bit,bad):
  if mode==1:return min(self.node(p,c,3,bit,bad),self.node(p,c,2,bit,bad)) if p%4==1 and gcd(p+1,bad)==1 else self.node(p,c,3,bit,bad)
  sp=(mode==2);e=c+((1-c)%4 if sp else c%2);step=4 if sp else 2;best=B+1;ct=0
  while ct<self.hd and p**e<best:
   y=self.sigma(p,e)
   if gcd(y,bad)>1 or y%31**3==0:e+=step;continue
   ct+=1;y,ch,out=self.info(p,e);cc=[(q,k,bit&self.desc(q)) for q,k in ch if not (bit>>self.C[q])&1];a=p**e*out;cs=[self.node(q,k,0,b,bad) for q,k,b in cc];a*=prod(cs);best=min(best,a)
   if mode==3:
    for (q,k,b),w in zip(cc,cs):best=min(best,a//w*self.node(q,k,1,b,bad))
   e+=step
  return min(best,p**e)
 def score(self,P,row):
  if row is None:return B+1
  fixed,lock,X,A,known,lb=row;roots={p:val(A,p) for p in self.ix.factors(A)};additional=known.keys()-roots.keys();mask=self.ix.outside(A);outer=mask # additional unowned named roots kept inside mask, no double-charge
  bits=sum(1<<self.C[p] for p in set(fixed)|set(roots) if p in self.C);bad=prod(BAD);vals=[self.node(p,c,0,bits&self.desc(p),bad) for p,c in roots.items()];z=X*outer*prod(vals)
  if not lock:z=min([z]+[z//w*self.node(p,c,1,bits&self.desc(p),bad) for (p,c),w in zip(roots.items(),vals)])
  return max(z,lb)
 def siblings(self,h):
  p=self.r;d={};t=time.time()
  for e,L,D in candidates(h)[0]:
   P=((31,2),(331,h),(p,e));row=classify(P);v=self.score(P,row);d[e]=len(str(v))-1 if v<=B else None
  print(h,'closed',sum(x is None for x in d.values()),'min',min(x for x in d.values() if x is not None),'sec',time.time()-t,flush=True);return d
if __name__=='__main__':
 assert __debug__;hh=int(sys.argv[1]);hd=int(sys.argv[2]);d=Ledger(hh,hd,True).siblings(hh);fp=HERE/f'Root31Packet{hh}.json';z={'h':hh,'head':hd,'rows':d};
 if '--save' in sys.argv:fp.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 else:assert json.loads(fp.read_bytes())==json.loads(json.dumps(z))
