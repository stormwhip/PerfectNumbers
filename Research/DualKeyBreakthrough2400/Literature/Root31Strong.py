"""Independent affine/projective authenticators available. Multiplicity of real emitters, exactly one node owner, no composite labels."""
from pathlib import Path
from functools import cache
from collections import defaultdict
import sys,json,gzip,time
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from Root31Packet import Ledger,Index,W,R,rough,prime,json
sys.path.insert(0,str(R/'NightSevenForest'/'Release'));import PrimeCheck as EC
@cache
def bank():return json.loads(gzip.decompress((HERE/'Root31Library.json.gz').read_bytes()))
@cache
def proved(n):
 if n<2**64:return prime(n)
 v=n
 while v>=2**64:
  rows=bank()[str(v)]
  for row in rows:
   assert row[0]==v;v=EC.level(*row)
 return prime(v)
class Strong(Ledger):
 def __init__(self,h,hd,auth):
  d=json.loads((W/f'Best{172 if h==192 else h}.json').read_bytes());P=d['owners'];self.nodes={q for q,p in P if q<2**64 or str(q) in bank()}|set(d['roots'])|set(rough(h)[2])|{3,5,13,17,23,29,37,41,43};self.nodes-={31,331};self.ix=Index(self.nodes);self.kids=defaultdict(list);self.r=max(rough(h)[2]);self.h=h;self.hd=hd;self.C={q:i for i,q in enumerate(self.nodes)};self.memo={};self.auth=auth;self.seen=set();assert len(dict(P))==len(P)
  for q,p in P:
   if q in self.nodes and p in self.nodes:self.kids[p].append(q)
  self.gens=0
 @cache
 def node(self,p,c,mode,bit,bad):
  # A non-reached unverified label is allowed only in the residual stripping mask. It may not enter a root or genuine activated node. All activated roots are passed here; prime validation also covers every p emitted as a child.
  assert not self.auth or proved(p);self.seen.add(p);return super().node(p,c,mode,bit,bad)
 def score(self,P,row):
  if row is not None:
   # A hostile uncertified label in the stripping mask could share prime factors of an active label. The frozen graph lists genuine primes, but acceptance must not rely on that: test pairwise-coprimality for all labels cheaply as individual prime labels are activated. Ix.factors assumes pairwise coprime for traversing, so verify exact factor values as well as primality at charge point.
   for q in self.ix.factors(row[3]):assert q in self.nodes
  return super().score(P,row)
if __name__=='__main__':
 assert __debug__;hh=int(sys.argv[1]);hd=int(sys.argv[2]);fp0=HERE/f'Root31Strong{hh}.json'
 if '--save' in sys.argv and fp0.exists() and json.loads(fp0.read_bytes())['head']==hd:
  print('already sealed; use --verify for cold replay',hh);sys.exit(0)
 s=Strong(hh,hd,'--discover' not in sys.argv);a=s.siblings(hh);z={'h':hh,'head':hd,'rows':a};fp=HERE/f'Root31Strong{hh}.json';print('activated',len(s.seen),sum(q>=2**64 for q in s.seen),flush=True)
 if '--save' in sys.argv and s.auth:fp.write_text(json.dumps(z,separators=(',',':'))+'\n',encoding='utf8')
 elif '--verify' in sys.argv:assert json.loads(fp.read_bytes())==json.loads(json.dumps(z))
