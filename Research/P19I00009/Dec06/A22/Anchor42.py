"""Last high anchor root: validate FactorDB discovery by offline divisibility and Pocklington."""
import json,sys
from pathlib import Path
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from AnchorDelta import assess,H,R,E,O,ROOT,SCOPE,exact_split,verify_prime

P=5956707000538571084106691363703
Q=164446796105869041894952007169259881366870041
C=62798423616706318891426001
BOOK={str(P):[(3119844112715669,1,2)],str(Q):[(C,1,2)],str(C):[(779581691991785869,1,2)]}

def work():
    _,_,fixed=H.K.setup(); reg=O.owner_registry()
    @cache
    def ck(q):return verify_prime(q,BOOK,reg) if str(q) in BOOK else reg(q)
    O.owner_registry=lambda:ck
    zz=json.loads(H.K.subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==SCOPE and R.C.sigma(61,42)==P*Q and all(ck(q) for q in (P,Q))
    sr=SCOPE+[61,42];r={**dict(zz['rows']),61:42};hints=(*fixed,P,Q,37,61,13,3)
    z=assess(r,sr,hints)
    if not z['closed']:
        ax=exact_split(r,Q,E.split(r,Q));ls=[assess({**r,Q:e},sr+[Q,e],hints) for e in ax['spectrum']]
        z=dict(scope=sr,closed=all(w['closed'] for w in ls),split=ax,leaves=ls,remaining=[v['scope'] for v in ls if not v['closed']])
    return z

if __name__=='__main__':
    assert __debug__; print(json.dumps(work(),sort_keys=True))
