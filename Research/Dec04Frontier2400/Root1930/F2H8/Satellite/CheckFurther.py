"""Cold replay the 14→5 refinement with one separately checked ECPP chain."""
from collections import Counter
from hashlib import sha256
import gzip,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from CheckFactors import U, C as SAT, check
from Check import SCOPE, ROOT1930, verify_summary, load_registry
from BigPrime import prime64

DIGEST='e4770c19d7a4e03b3b272b7bc1dfd4928cb8a117f6b92f222e69da3c561f3dfe'
SMALL=(798872521,33956334856021)
LARGE=7265156149453162894712237897179539287905206408500801
EXPECTED={87651:2,97926:2,102962:4,102963:6,102981:10}


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    check()
    extra=load_registry(HERE/'DaughterRegistry.json')
    existing=load_registry(ROOT1930/'Registry.json')
    if not (all(prime64(p) for p in SMALL) and extra(LARGE)
            and sum(SAT**j for j in range(5))==SMALL[0]*SMALL[1]*LARGE):
        raise ValueError('incorrect satellite fourth-row factorization')
    raw=gzip.decompress((HERE/'Further.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in SCOPE)
    opened={}
    res=verify_summary(seed,raw.decode('ascii'),registry=lambda p: existing(p) or extra(p),collect_open=False,
                       open_selector=lambda l,d,st:opened.update({l:dict(st.exact).get(U)}))
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,38407,5,EXPECTED):raise ValueError('exact partial receipt mismatch')
    print(json.dumps({'status':'OPEN','closed':res.closed_leaves,'open':res.open_leaves,'residual_by_U':{str(k):v for k,v in Counter(opened.values()).items()},'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
