"""Adaptive certificate per direct (331 exponent, true largest forced root exponent) with exact sigma integrality. Only deterministic prime witnesses. No inherited forest from discovery."""
from pathlib import Path
from functools import cache
from math import prod,gcd,isqrt
from fractions import Fraction as F
import sys,json,time
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Subrows import hs,rough,candidates,scale,primeparts
from Root31Arithmetic import B,S,val,prime,ps,RT
bad=7*11*19
@cache
def factors(y):
 ds,res=primeparts(y);return tuple(sorted(ds)),res
@cache
def sigma(p,e):return S(p,e)
def classify(P):
 fixed=dict(P);lock=any(e%2 for p,e in P);X=prod(p**e for p,e in P);u=[sigma(p,e)//(1+e%2) for p,e in P];F0=prod(u)
 if gcd(F0,bad)>1 or any(val(F0,p)>e for p,e in P):return None
 a0=F0
 for p,e in P:a0//=p**val(a0,p)
 # prime bank from all exact outputs; no need to fully factor. Root list certified small labels.
 h=P[1][1];g,Z,roots=rough(h);rs=set(roots)
 for y in u[2:]:rs.update(factors(y)[0]);
 rs-=set(fixed);ds={r:val(a0,r) for r in rs};ds={p:c for p,c in ds.items() if c>0};lo=X*a0
 if lo>B:return None
 # min exponent per Euler location. Each named odd factor -> parity correction, one local coupon, and exact return max OPN H.
 odd=prod(p for p,c in ds.items() if c%2);roughok=(Z>1 and a0%Z==0 and gcd(a0//Z,Z)==1 and gcd(odd,Z)==1);roughmass=(RT+1 if roughok else 1);must=(lock or roughok and Z%4==3)
 best=odd*roughmass
 def outside(m):
  for p,e in P:m//=p**val(m,p)
  return m
 if not lock:
  if roughok and not must:best=min(best,odd)
  for q,c in ds.items():
   if c%2 and q%4==1 and gcd(q+1,bad)==1:
    m=outside((q+1)//2);base=odd//q*roughmass;best=min(best,max(base,odd//q*m//gcd(odd//q,m)))
 if lo*best>B:return None
 I=F(F0*(1+lock),X);ab=I*prod(F(sigma(p,c+c%2),p**(c+c%2)) for p,c in ds.items());loab=ab
 if not lock:
  for q,c in ds.items():
   if q%4!=1 or gcd(q+1,bad)>1:continue
   x=c+(1-c)%4;y=c+c%2;loab=min(loab,ab*F(sigma(q,x)*q**y,sigma(q,y)*q**x))
 if loab>2:return None
 return fixed,lock,X,a0,ds,lo*best

def branch(row,p):
 fixed,lock,X,A,ds,lb=row;v=ds[p];base=X*A//p**v;es=[]
 for sp in range(1+int(not lock and p%4==1 and gcd(p+1,bad)==1)):
  e=v+((1-v)%4 if sp else v%2);step=4 if sp else 2
  while base*p**e<=B:
   z=sigma(p,e)//(1+sp)
   if gcd(z,bad)==1:es.append(e)
   e+=step
 return es
# Certificate grammar: null direct contradictions, {p, [(e,subtree),...]} exhaust all direct-live after checked p; candidates disproved immediately by classify needn't be stored. Only the explicitly declared success roots are claims.
HITS=0
def search(P,row,depth,fuel):
 global HITS
 HITS+=1
 if row is None:return 1
 if depth==0 or fuel[0]<=0:return 0
 ps=sorted(row[4],reverse=True);found=[]
 for p in ps[:4]:
  ch=[];n=0
  for e in branch(row,p):
   pp=P+((p,e),);a=classify(pp)
   if a is not None:
    ch.append((e,a));n+=1
    if n>5 or (depth<=1 and n):break
  else:
   if not ch:return [p,[]]
   found.append((n,p,ch))
 for n,p,ch in sorted(found,key=lambda x:(x[0],-x[1])):
  cc=[]
  for e,a in ch:
   fuel[0]-=1;ans=search(P+((p,e),),a,depth-1,fuel)
   if not ans:break
   cc.append([e,ans])
  else:return [p,cc]
 return 0
def audit(P,row,tree):
 if tree==1:assert row is None;return
 assert row is not None;p,ch=tree;assert p in row[4];d=dict(ch);assert len(d)==len(ch)
 for e in branch(row,p):
  pp=P+((p,e),);a=classify(pp)
  if a is not None:assert e in d;audit(pp,a,d.pop(e))
 assert not d

def run(discover):
 path=HERE/'Root31Leaves.json';res={} if discover else json.loads(path.read_bytes());summary={}
 for h in hs:
  if h in (172,280):continue
  rr=rough(h)[2];p=max(rr);z={};tot=0
  for e,L,D in candidates(h)[0]:
   P=((31,2),(331,h),(p,e));tag=str(e)
   if not discover:
    if tag in res[str(h)]:audit(P,classify(P),res[str(h)][tag]);tot+=1
    continue
   a=classify(P)
   if a is None:ans=1
   # Early non-success is NOT rejection; small prefix only attempt depth 1 if far below threshold.
   else:
    digs=len(str(a[-1]))-1
    if digs<1250:continue
    depth=1 if digs<1750 else (2 if digs<2150 else 4)
    if h==192 and digs<2000:continue
    ans=search(P,a,depth,[20])
   if ans:z[tag]=ans;tot+=1
  if discover:res[str(h)]=z
  summary[str(h)]=tot;print(h,tot,flush=True)
 if discover:path.write_text(json.dumps(res,separators=(',',':'))+'\n',encoding='utf8')
 print('counts',summary,'nodes',HITS,flush=True)
if __name__=='__main__':assert __debug__;run('--save' in sys.argv)
