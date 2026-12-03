"""Cold replay a partial exact (19,30):f2:h12 second cell."""
import gzip,json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'ProofTreeV22'))
from BigPrime import prime64,load_registry
from Verify import verify_summary
T=243270318891483838103593381595151809701
Q=1517447385988826624856071573502814124388188817307601190223067900871037679977
SAT=6169122262538799894877
SEED=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {Q} 12\n'
DIGEST='0e0057aa506cdecb025ef0576a0963f9ceb8b2d66b271b80b75b84729ac3e158'


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    old=load_registry(HERE.parent/'Registry.json')
    add=load_registry(HERE/'SatelliteRegistry.json')
    sg=sum(Q**j for j in range(13)); named=(1897949,4514587723309,SAT)
    if not (all(prime64(p) for p in named[:2]) and add(SAT) and all(sg%p==0 and sg%p**2 for p in named)):
        raise ValueError('incorrect satellite factors or valuation')
    raw=gzip.decompress((HERE/'Partial.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected partial tree digest')
    opened={}
    chk=verify_summary(SEED,raw.decode('ascii'),registry=lambda p:old(p) or add(p),collect_open=False,
                       open_selector=lambda l,d,st:opened.update({l:dict(st.exact).get(SAT)}))
    if (chk.proved,chk.closed_leaves,chk.open_leaves,opened)!=(False,604,4,{2:1,3:2,4:4,776:6}):
        raise ValueError('exact partial receipt mismatch')
    print(json.dumps({'status':'OPEN','key':[19,30],'f':2,'h':12,'closed':chk.closed_leaves,
                      'open':chk.open_leaves,'residual_satellite_exponents':list(opened.values()),'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
