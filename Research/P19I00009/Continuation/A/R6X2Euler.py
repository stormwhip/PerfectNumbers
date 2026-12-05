"""Exact linear-Euler partition for x2 and further named-owner refinements."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6X2Tree import *
Q=111753857;C4=72205063794461640143551;C8=10752081292096780253966101711

def check():
 r,a,h,g=state();assert 1 in a['open'];r[P]=1;s=S+[P,1];assert R.C.sigma(P,1)==2*41*Q
 d=exact_split(r,Q,E.split(r,Q));assert d['spectrum']==list(range(2,81,2));ls=[]
 for j in d['spectrum']:
  w={**r,Q:j};t=s+[Q,j];v=cheap(w,t,h)
  q=next((q for q in (C4,C8,36079829281) if R.C.sigma(Q,j)%q==0),None) if j<34 else None
  if not v:v=node(w,t,q,h) if q is not None else leaf(w,t,h)
  ls.append(v);print('euler-once',j,v['closed'],file=sys.stderr,flush=True)
 return dict(scope=s,split=d,leaves=ls,closed=all(z['closed'] for z in ls))
if __name__=='__main__':print(json.dumps(check()))
