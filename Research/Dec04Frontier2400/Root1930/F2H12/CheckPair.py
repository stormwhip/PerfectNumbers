"""Cold replay the p=1 paired anchor refinement; h12 remains OPEN."""
from hashlib import sha256
from pathlib import Path
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Check import SEED,SAT,load_registry,verify_summary

DIGEST='1cee2036cef58095f93eb404f2e6bfe45c8c1d26bf91995b451819744971fca1'
SECOND=4514587723309


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    regs=[load_registry(p) for p in (HERE.parent/'Registry.json',HERE/'SatelliteRegistry.json',HERE/'OwnerRegistry.json')]
    reg=lambda p:any(c(p) for c in regs)
    raw=gzip.decompress((HERE/'Pair.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    opened={}
    def observe(l,d,st):
        f=dict(st.exact)
        opened[l]=(f.get(SAT),f.get(SECOND))
    res=verify_summary(SEED,raw.decode('ascii'),registry=reg,collect_open=False,open_selector=observe)
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,2970,3,{3:(1,2),4:(1,4),3608:(4,None)}):
        raise ValueError('wrong exact paired receipt')
    print(json.dumps({'status':'OPEN','key':[19,30],'f':2,'h':12,'closed':res.closed_leaves,'open':res.open_leaves,
                      'residual_satellite_pairs':list(opened.values()),'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
