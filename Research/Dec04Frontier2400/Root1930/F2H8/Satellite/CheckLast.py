"""Cold replay the exact 5→3 refinement and independently certify donor factors."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from math import prod
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from CheckFactors import U,check
from Check import SCOPE,ROOT1930,verify_summary,load_registry

DIGEST='0d897f37cbfd044e106b022b36665503fac161be663d73cc7679ad15df66d426'
EXPECTED={87651:2,97926:2,102986:10}
ROWS={4:(241,461,23378461,5312491,1205200111,21312642506967988991,19234336258034936411),
      6:(43,162648193,30004961071,205250627,1177313038982557,351011567770560009074577472847738094413492575232349296987)}


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    check()
    old=load_registry(ROOT1930/'Registry.json')
    daughter=load_registry(HERE/'DaughterRegistry.json')
    donor=load_registry(HERE/'DonorRegistry.json')
    for h,ps in ROWS.items():
        if len(ps)!=len(set(ps)) or not all(donor(p) for p in ps) or sum(U**i for i in range(h+1))!=prod(ps):
            raise ValueError(f'incorrect donor output at height {h}')
    raw=gzip.decompress((HERE/'Last.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in SCOPE)
    opened={}
    res=verify_summary(seed,raw.decode('ascii'),registry=lambda p:old(p) or daughter(p) or donor(p),collect_open=False,
                       open_selector=lambda l,d,st:opened.update({l:dict(st.exact).get(U)}))
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,38411,3,EXPECTED):raise ValueError('exact partial receipt mismatch')
    print(json.dumps({'status':'OPEN','closed':res.closed_leaves,'open':res.open_leaves,'residual_by_U':{str(k):v for k,v in Counter(opened.values()).items()},'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
