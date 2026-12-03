"""Cold proof of one complete (19,30):f=2,h=8 second cell."""
from hashlib import sha256
from pathlib import Path
from math import prod
import gzip,json,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from CheckFactors import U,C as SAT,check
from Check import SCOPE,ROOT1930,verify_summary,load_registry
from CheckLast import ROWS
from CheckFurther import SMALL as FOUR_SMALL,LARGE as FOUR_LARGE
from BigPrime import prime64

DIGEST='2bf00ca49638b522c4d3e64246543c5e1ee900d9d2a1bec28cb42fb3970cbf0f'
P6=(43,43,8821,67103,32176372101382638403,2390370731328165677987487339815394209,
    32867438363907934048781668387244880736854139)
U10_OWNERS={4:7739791234454680485496361,8:7177483860886786981058300286756834751,
            16:3588526893367015058195078208171336217164218047280003551516016260357915828129864678026364298039758241}


def verify():
    if not __debug__:raise ValueError('assertions required by native verifier')
    check()
    regs=[load_registry(path) for path in (ROOT1930/'Registry.json', HERE/'DaughterRegistry.json',
          HERE/'DonorRegistry.json', HERE/'U10Owners.json', HERE/'P6Registry.json')]
    reg=lambda p:any(cert(p) for cert in regs)
    sig=lambda p,e:sum(p**j for j in range(e+1))
    for h, ps in sorted(ROWS.items()):
        if len(ps)!=len(set(ps)) or not all(reg(p) for p in ps) or sig(U,h)!=prod(ps):
            raise ValueError(f'incorrect exact U factorization at height {h}')
    if not (all(prime64(p) for p in FOUR_SMALL) and reg(FOUR_LARGE)
            and sig(SAT,4)==prod((*FOUR_SMALL,FOUR_LARGE))):
        raise ValueError('incorrect fourth-row factorization')
    if not all(reg(p) for p in P6) or sig(SAT,6)!=prod(P6):
        raise ValueError('incorrect sixth-row factorization')
    if not all(reg(p) and sig(1667947,h)%p==0 for h,p in U10_OWNERS.items()):
        raise ValueError('incorrect U10 forced-owner output')
    raw=gzip.decompress((HERE/'Complete.tree.gz').read_bytes())
    if sha256(raw).hexdigest()!=DIGEST:raise ValueError('unexpected complete tree digest')
    seed='V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in SCOPE)
    res=verify_summary(seed,raw.decode('ascii'),registry=reg,collect_open=False)
    if (res.proved,res.closed_leaves,res.open_leaves)!=(True,38889,0):
        raise ValueError('exact complete receipt mismatch')
    return {'status':'PROVED','key':[19,30],'f':2,'h':8,
            'closed':res.closed_leaves,'open':res.open_leaves,'sha256':DIGEST}


if __name__=='__main__':
    print(json.dumps(verify(),sort_keys=True))
