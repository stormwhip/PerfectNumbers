"""Exact required second-prime partitions on x2 heights."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6X2Bank as K
from R6X2Bank import *

def ready():
 z=json.loads((HERE/'R6X2Extra.json').read_bytes());K.EXBOOK.update({int(k):v for k,v in z['book'].items()});r,a,h,g=init();extra=[]
 for k,v in z['groups'].items():
  assert all(O.owner_registry()(q) and part(P,int(k))%q==0 for q in v);extra+=v;g[int(k)]=sorted(set(g[int(k)])|set(v))
 return r,a,tuple(sorted(set(h)|set(extra))),g

def node(w,t,q,h):
 d=exact_split(w,q,E.split(w,q));ls=[]
 for e in d['spectrum']:
  z=leaf({**w,q:e},t+[q,e],h);ls.append(z);print(t[-1],q,e,z['closed'],file=sys.stderr,flush=True)
 return dict(scope=t,split=d,leaves=ls,closed=all(z['closed'] for z in ls))

def check(e):
 r,a,h,g=ready();assert e in a['open'];w={**r,P:e};s=S+[P,e];ns={q for d,qs in g.items() if (e+1)%d==0 for q in qs};q=max(ns);return node(w,s,q,h)
if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
