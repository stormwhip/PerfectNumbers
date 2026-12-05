"""Exact product certificates specific to four h42 fixed-Euler residual parents."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42EulerResidual as Z
U=460052227060369
FS={(6,):(1499,2910251,228367063,2529331840321372536454313,3520849463873916367326781045637),
    (8,):(3,3,37,2251,1499953789,U,35507520037132084708851784150212635695103185429022860146996051444883),
    (2,4):(11,11,136648921,17568652721,154205020822640192953988579463316524901),
    (2,6):(113,12760903,184524108513949,41389302835744827936400079,860878271801905685427694424053118986939)}


def setup(seq):
    r,s,h,p=Z.setup(2);old=Z.H.O.owner_registry();ec=Z.H.registry((HERE/'H42EulerReturnPrimes.json',));Z.H.O.owner_registry=lambda:lambda t:old(t) or ec(t)
    for k,e in enumerate(seq):
        assert e in Z.H.F.E.split(r,p);r[p]=e;s += [p,e]
        fs=(3,1499953789,U) if k+1<len(seq) else FS[seq]
        assert prod(fs)==Z.H.F.R.C.sigma(p,e) and all(Z.H.O.owner_registry()(q) for q in fs);h=(*h,*fs);p=fs[-1]
    return r,s,h,p


def check(seq):
    r,s,h,p=setup(seq);hi={(6,):14,(8,):6,(2,4):10,(2,6):10}[seq];ax=Z.exact_split(r,p,list(range(2,hi+1,2)))
    kids=[Z.close_leaf({**r,p:e},s+[p,e],h) for e in ax['spectrum']];assert all(v['closed'] for v in kids)
    return dict(scope=s,split=ax,leaves=kids,closed=True)


if __name__=='__main__':print(json.dumps(check(tuple(map(int,sys.argv[1:])))))
