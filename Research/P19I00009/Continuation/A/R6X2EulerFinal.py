"""ECPP-funded second pass on the actual linear Euler branch, not other x2 heights."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6X2Euler import *
from BigPrime import PrimeRegistry

def check():
 r,a,h,g=state();z=json.loads((HERE/'R6X2EulerReceipt.json').read_bytes());assert z['scope']==S+[P,1] and z['split']==exact_split({**r,P:1},Q,E.split({**r,P:1},Q));reg=O.owner_registry();book=json.loads((HERE/'R6X2EulerChains.json').read_bytes());ec=PrimeRegistry(book);assert all(ec(int(q)) for q in book);O.owner_registry=lambda:lambda q:ec(q) if str(q) in book else reg(q);hs=tuple(sorted(set(h)|set(map(int,book))|{78364721075406503,8432294693707478051,1003903830183227,839076406342729,430200978967703,22720552270621409,288359,6463073}));assert all(O.owner_registry()(q) for q in hs)
 r[P]=1;s=S+[P,1];out=[];prior=[v['scope'][-1] for v in z['leaves'] if not v['closed']];assert prior==[2,4,6,8,10,12,14,16,18,20,22,28,30]
 for e in (6,10,12,16,18,20,22,28,30):
  w={**r,Q:e};t=s+[Q,e];q=max(x for x in hs if R.C.sigma(Q,e)%x==0);v=node(w,t,q,hs);print('paid',e,v['closed'],file=sys.stderr,flush=True);out.append(v)
 cut=[v['scope'][-1] for v in out if v['closed']];return dict(scope=s,split=z['split'],prior_remaining=prior,excluded=cut,remaining=sorted(set(prior)-set(cut)),closed=False,trees=out)
if __name__=='__main__':print(json.dumps(check(),sort_keys=True))
