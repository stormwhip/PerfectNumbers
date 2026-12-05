"""Additional compulsory spectra on the six residual x6 leaves."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import X6Residual as Z
K=Z.K
FS={(2,1,4,2):(3,1291,2668446877387723,150866469843785023,768649737836525336749,98600716532378929895582207635048739113137701668443681596766622621),
    (2,1,6,2):(61,811,22669,59886433,1057117668367171),
    (2,1,6,4):(71,9089701,91399571,85451079801729233215644198394740604709891949241),
    (2,4,2):(3,127,223,835099,8822743,5741438358057588516533586553),
    (4,2,2):(3,4651,200368943947087620430150194239097877),
    (10,2,2):(3,73,10513,20509,423512399721148688062935513959086602607)}


def setup(seq):
    r,s,h=Z.setup();prefix=();assert seq in Z.HOLD
    for e in seq:
        p=Z.AX[prefix];assert e in K.E.split(r,p);r[p]=e;s+=[p,e];prefix+= (e,)
    old=K.O.owner_registry();ec=K.registry((HERE/'X6LowerPrimes.json',HERE/'X6LowestPrimes.json'));K.O.owner_registry=lambda:lambda q:old(q) or ec(q)
    fs=FS[seq];assert prod(fs)==K.R.C.sigma(*s[-2:]) and all(K.O.owner_registry()(p) for p in fs)
    return r,s,(*h,*fs),fs[-1]


def check(seq):
    r,s,h,p=setup(seq);ax=Z.exact_split(r,p,K.E.split(r,p));leaves=[]
    for e in ax['spectrum']:
        w={**r,p:e};child=s+[p,e]
        if seq==(2,1,6,2) and e==2:
            q=100107297749175417343629751;old=K.O.owner_registry();ec=K.registry((HERE/'X6SquareTailPrimes.json',));K.O.owner_registry=lambda:lambda t:old(t) or ec(t)
            assert ec(q) and K.R.C.sigma(p,2)==3*61**2*q
            sub=Z.exact_split(w,q,list(range(2,13,2)));kids=[Z.close_leaf({**w,q:j},child+[q,j],(*h,q)) for j in sub['spectrum']]
            assert all(v['closed'] for v in kids);leaves.append(dict(scope=child,closed=True,split=sub,children=kids))
        else:leaves.append(Z.close_leaf(w,child,h))
    assert all(v['closed'] for v in leaves)
    return dict(scope=s,split=ax,leaves=leaves,closed=True)


if __name__=='__main__':print(json.dumps(check(tuple(map(int,sys.argv[1:])))))
