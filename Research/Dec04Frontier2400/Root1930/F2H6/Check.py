"""Replay only the exact h6 Euler-anchor/43² subroute; never count h6 as closed."""
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'ProofTreeV22'))
from BigPrime import load_registry
from Verify import verify_summary
T=243270318891483838103593381595151809701
Q=1517447385988826624856071573502814124388188817307601190223067900871037679977
ANCHOR=43534329360652033
SEED=f'V22SEED1\nbound 2400\nexact 19 30\nexact 43 2\nexact {ANCHOR} 1\nexact {T} 2\nexact {Q} 6\n'
DIGEST='e739cc48047f29abb1896cdd6632c73311c9122b30b14e21baaa20ea7bc2d5ee'


def verify():
    if not __debug__:raise ValueError('assertions required by native verifier')
    old=load_registry(HERE.parent/'Registry.json')
    new=load_registry(HERE/'RouteRegistry.json')
    reg=lambda q:old(q) or new(q)
    sq=sum(Q**i for i in range(7))
    if not all(reg(p) and sq%p==0 and sq%p**2 for p in (43,ANCHOR)):
        raise ValueError('wrong root valuations')
    raw=gzip.decompress((HERE/'Dominant.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected proof digest')
    res=verify_summary(SEED,raw.decode('ascii'),registry=reg,collect_open=False)
    if (res.proved,res.closed_leaves,res.open_leaves)!=(False,8268,666):
        raise ValueError('wrong partial exact route receipt')
    return {'status':'OPEN','kind':'EXACT_SUBROUTE','key':[19,30],'f':2,'h':6,'exact':{ANCHOR:1,43:2},
            'closed':res.closed_leaves,'open':res.open_leaves,'sha256':DIGEST}


if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
