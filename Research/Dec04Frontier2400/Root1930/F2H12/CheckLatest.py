"""Cold replay h12 to its two exact residual branches."""
from hashlib import sha256
from pathlib import Path
from math import prod
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Check import SEED,SAT,load_registry,verify_summary
from CheckPair import SECOND
DIGEST='9f89cd5c3c615a289bc7adc7d1a6a91bac616c7cfa2f39cf2aac5d76e6d0d7f2'
FACTORS=(11,241,64664194841,2423253132967578456940491800843208191)


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    regs=[load_registry(p) for p in (HERE.parent/'Registry.json',HERE/'SatelliteRegistry.json',
                                    HERE/'OwnerRegistry.json',HERE/'FollowRegistry.json')]
    reg=lambda p:any(c(p) for c in regs)
    if not all(reg(p) for p in FACTORS) or sum(SECOND**j for j in range(5))!=prod(FACTORS):
        raise ValueError('wrong secondary fourth output factorization')
    raw=gzip.decompress((HERE/'Latest.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    opened={}
    def observe(l,d,st):
        f=dict(st.exact)
        opened[l]=(f.get(SAT),f.get(SECOND))
    res=verify_summary(SEED,raw.decode('ascii'),registry=reg,collect_open=False,open_selector=observe)
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,3037,2,{3:(1,2),3747:(4,None)}):
        raise ValueError('wrong exact paired receipt')
    print(json.dumps({'status':'OPEN','key':[19,30],'f':2,'h':12,'closed':res.closed_leaves,'open':res.open_leaves,
                      'residual_satellite_pairs':list(opened.values()),'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
