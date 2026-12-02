"""Cold replay the independently isolated 21→14 focused stage (still OPEN)."""
from collections import Counter
from hashlib import sha256
import gzip,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from CheckFactors import U, check
from Check import SCOPE, ROOT1930, verify_summary, load_registry

DIGEST='28a9a8d8e6c0741b630c255b79a17bb8a3ec7b927878ef71f9deff07dc3dd9e6'
EXPECTED={87570:2,87571:2,89317:2,92618:2,92620:2,93898:2,93899:2,93900:2,
          95865:2,97478:2,97481:2,102192:4,102193:6,102211:10}


def main():
    if not __debug__:raise ValueError('assertions required by native verifier')
    check()
    raw=gzip.decompress((HERE/'Focused.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected tree digest')
    seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in SCOPE)
    opened={}
    res=verify_summary(seed,raw.decode('ascii'),registry=load_registry(ROOT1930/'Registry.json'),collect_open=False,
                       open_selector=lambda l,d,st:opened.update({l:dict(st.exact).get(U)}))
    if (res.proved,res.closed_leaves,res.open_leaves,opened)!=(False,37874,14,EXPECTED):raise ValueError('exact partial receipt mismatch')
    print(json.dumps({'status':'OPEN','closed':res.closed_leaves,'open':res.open_leaves,'residual_by_U':{str(k):v for k,v in Counter(opened.values()).items()},'sha256':DIGEST},sort_keys=True))


if __name__=='__main__':main()
