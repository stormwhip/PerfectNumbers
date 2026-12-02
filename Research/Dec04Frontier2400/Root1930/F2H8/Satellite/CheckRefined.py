"""Cold replay the standalone donor-refined tree (still OPEN)."""
from collections import Counter
from hashlib import sha256
import gzip,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from CheckFactors import U, check
from Check import SCOPE, ROOT1930, verify_summary, load_registry

DIGEST='4959ea17d6f1f1000301c82a8c092c1674bb64b37c2558a0a93a4f196749e73c'
EXPECTED={87570:2,87571:2,87735:2,88174:2,88573:2,91874:2,91876:2,92406:2,
          93112:2,93113:2,93114:2,95079:2,96692:2,96695:2,96697:2,96698:2,
          99616:4,99617:6,99618:8,99619:10,99764:None}


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    check()
    raw=gzip.decompress((HERE/'Refined.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in SCOPE)
    opened={}; depths={}
    def observe(l,d,st):
        opened[l]=dict(st.exact).get(U)
        depths[l]=d
    res=verify_summary(seed,raw.decode('ascii'),registry=load_registry(ROOT1930/'Registry.json'),collect_open=False,open_selector=observe)
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,35674,21,EXPECTED):raise ValueError('exact partial receipt mismatch')
    print(json.dumps({'status':'OPEN','closed':res.closed_leaves,'open':res.open_leaves,'residual_by_U':{str(k):v for k,v in Counter(opened.values()).items()},'max_depth':max(depths.values()),'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
