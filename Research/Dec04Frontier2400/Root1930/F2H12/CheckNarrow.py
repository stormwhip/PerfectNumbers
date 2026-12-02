"""Cold replay the independently preserved four-to-two h12 refinement."""
from hashlib import sha256
from pathlib import Path
from math import prod
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Check import SEED,Q,SAT,prime64,load_registry,verify_summary

DIGEST='21d7793f834d948644bc588d4baa66cfe9f1c8f58dc189dff9ee60265d2ee6ad'
ROWS={2:(3,67,4002049,14624042394673,1748974483,1849768523077),
      6:(7,967429,2339303,347068849044103891986183353113887069680444387228721422443093598362512088947052752803945701763936321,10025845530381204343)}


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    registries=[load_registry(p) for p in (HERE.parent/'Registry.json',HERE/'SatelliteRegistry.json',HERE/'OwnerRegistry.json')]
    reg=lambda p:any(c(p) for c in registries)
    sg=sum(Q**j for j in range(13))
    if not all(reg(p) and sg%p==0 and sg%p**2 for p in (1897949,4514587723309,SAT)):
        raise ValueError('incorrect fixed satellite factors')
    for h,ps in ROWS.items():
        if not all(reg(p) for p in ps) or sum(SAT**i for i in range(h+1))!=prod(ps):
            raise ValueError(f'incorrect complete factorization at height {h}')
    raw=gzip.decompress((HERE/'Narrow.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    opened={}
    res=verify_summary(SEED,raw.decode('ascii'),registry=reg,collect_open=False,
                       open_selector=lambda l,d,st:opened.update({l:dict(st.exact).get(SAT)}))
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,1155,2,{2:1,1060:4}):
        raise ValueError('wrong exact partial receipt')
    print(json.dumps({'status':'OPEN','key':[19,30],'f':2,'h':12,'closed':res.closed_leaves,'open':res.open_leaves,
                      'residual_satellite_exponents':list(opened.values()),'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
