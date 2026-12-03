"""Cold proof of exact (19,30):f=2,h=12, using local prime certificates only."""
from hashlib import sha256
from pathlib import Path
from math import prod
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'ProofTreeV22'))
from BigPrime import load_registry
from Verify import verify_summary
T=243270318891483838103593381595151809701
Q=1517447385988826624856071573502814124388188817307601190223067900871037679977
SAT=6169122262538799894877
SECOND=4514587723309
SEED=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {Q} 12\n'
ROWS=(
    (SAT,2,(3,67,4002049,14624042394673,1748974483,1849768523077)),
    (SAT,6,(7,967429,2339303,347068849044103891986183353113887069680444387228721422443093598362512088947052752803945701763936321,10025845530381204343)),
    (SECOND,4,(11,241,64664194841,2423253132967578456940491800843208191)),
    (43626737954987059,2,(3,379,1673959775367729532471404408493)),
    (74935097,4,(254758142256301,123769326528677161)),
    (1897949,6,(71,658338281898380288326429650034154981)),
    (320041,10,(11273468206155667242992371668424161764201039591954506211,)),
)
DIGEST='1d53393cf81a3a356338ea309a5bfc4bcc35f5f468a241649846b0dadad80cbf'


def verify():
    if not __debug__:raise ValueError('assertions required by native verifier')
    registries=[load_registry(p) for p in (HERE.parent/'Registry.json',HERE/'SatelliteRegistry.json',
                HERE/'OwnerRegistry.json',HERE/'FollowRegistry.json',HERE/'LinearRegistry.json',HERE/'FourRegistry.json')]
    reg=lambda p:any(c(p) for c in registries)
    sg=sum(Q**j for j in range(13))
    if not all(reg(p) and sg%p==0 and sg%p**2 for p in (1897949,SECOND,SAT)):
        raise ValueError('wrong fixed satellite divisors')
    for p,h,ps in ROWS:
        if not all(reg(q) for q in ps) or sum(p**i for i in range(h+1))!=prod(ps):
            raise ValueError(f'wrong certificate factorization at {p}^{h}')
    raw=gzip.decompress((HERE/'Complete.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected complete proof digest')
    res=verify_summary(SEED,raw.decode('ascii'),registry=reg,collect_open=False)
    if (res.proved,res.closed_leaves,res.open_leaves)!=(True,3439,0):
        raise ValueError('wrong exact complete receipt')
    return {'status':'PROVED','kind':'EXACT_SECOND','key':[19,30],'f':2,'h':12,
            'closed':res.closed_leaves,'open':res.open_leaves,'sha256':DIGEST}


if __name__=='__main__':print(json.dumps(verify(),sort_keys=True))
