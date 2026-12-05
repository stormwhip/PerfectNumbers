"""Replay factor witnesses; filter named Euler/ordinary rows against genuine bans."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6X2 import *
from Close22 import Roles
from Linear import part
P5=7051889418745114050753927210739763425061
P7=718109139587806068986390751613833703
P9=137347858430697640697523969553154542865995652822321833
P10=68945528648282584456231
P14=54013301007704992798140675967438024969800587
EXBOOK={P7:[(9986611002653,1),(1712075963738888790227,1)],1712075963738888790227:[(380049121,1),(1166463163,1)]}
def init():
 r,a=setup();reg=O.owner_registry();z=json.loads((HERE/'R6X2Factors.json').read_bytes());book={int(k):v for k,v in z['book'].items()};book.update(EXBOOK)
 @cache
 def ck(n):
  if n not in book:return reg(n)
  f=book[n];m=prod(q**e for q,e in f);assert m*m>n and (n-1)%m==0 and len(f)==len(set(q for q,e in f));assert all(e>=1 and ck(q) and any(pow(w,n-1,n)==1 and gcd(pow(w,(n-1)//q,n)-1,n)==1 for w in range(2,180)) for q,e in f);return True
 h=set(BASIC);groups={int(k):v for k,v in z['groups'].items()};groups[7]=sorted(set(groups[7]+[P7]));
 for d,fs in groups.items():
  assert all(ck(q) and part(P,d)%q==0 for q in fs);h.update(fs)
 h.update([P5,P7,P9,P10,P14]);assert all(ck(q) for q in h);O.owner_registry=lambda:ck
 # Removing a (provider,height) that forces banned output is valid for all named/anonymous roles.
 orig=Roles.V.ratio
 def ratio(p,e,targets,gaps,rows,out):
  if p in (5,7) or gcd(R.C.sigma(p,e),35)>1:return None
  return orig(p,e,targets,gaps,rows,out)
 Roles.V.ratio=ratio;return r,a,tuple(sorted(h)),groups
if __name__=='__main__':
 r,a,h,groups=init()
 for e in map(int,sys.argv[1:]):
  assert e in a['open'];print(json.dumps(leaf({**r,P:e},S+[P,e],h)),flush=True)
