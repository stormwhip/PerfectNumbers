"""Cold replay h12 with the sole residual at satellite exponent four."""
from hashlib import sha256
from pathlib import Path
from math import prod
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Check import SEED,SAT,load_registry,verify_summary
from CheckPair import SECOND
DIGEST='fd052c1f7613e4bbe6e93d1854016829e92ff1a7f01bfd56cb32f02f45b07f43'
ROWS={(43626737954987059,2):(3,379,1673959775367729532471404408493),
      (74935097,4):(254758142256301,123769326528677161),
      (1897949,6):(71,658338281898380288326429650034154981)}


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    regs=[load_registry(p) for p in (HERE.parent/'Registry.json',HERE/'SatelliteRegistry.json',
                                    HERE/'OwnerRegistry.json',HERE/'FollowRegistry.json',HERE/'LinearRegistry.json')]
    reg=lambda p:any(c(p) for c in regs)
    for (p,h), factors in ROWS.items():
        if not all(reg(q) for q in factors) or sum(p**j for j in range(h+1))!=prod(factors):
            raise ValueError(f'wrong donor row at {p}^{h}')
    raw=gzip.decompress((HERE/'OnlyFour.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    opened={}
    def observe(l,d,st):
        f=dict(st.exact)
        opened[l]=(f.get(SAT),f.get(SECOND))
    res=verify_summary(SEED,raw.decode('ascii'),registry=reg,collect_open=False,open_selector=observe)
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,3195,1,{4025:(4,None)}):
        raise ValueError('wrong exact paired receipt')
    print(json.dumps({'status':'OPEN','key':[19,30],'f':2,'h':12,'closed':res.closed_leaves,'open':res.open_leaves,
                      'residual_satellite_pairs':list(opened.values()),'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
