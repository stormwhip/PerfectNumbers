"""The complete factorization of the h14 secondary fourth power output."""
import json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H14Remaining as K
L=48779829603489476297440862220705251
M=2621273463735500528215839249069459235202930613854923163844077829615804279719900757745629402999099671


def check():
    r,s,h=K.setup((2,4));ec=K.H.registry((HERE/'H14FourTailPrimes.json',));old=K.H.O.owner_registry();K.H.O.owner_registry=lambda:lambda p:old(p) or ec(p)
    assert ec(L) and ec(M) and prod(K.QUARTIC)*L*M==K.H.R.C.sigma(K.H.Q,4)
    ax=K.exact_split(r,M,K.H.E.split(r,M));leaves=[]
    for e in ax['spectrum']:leaves.append(K.close_leaf({**r,M:e},s+[M,e],(*h,L,M)))
    assert all(v['closed'] for v in leaves);return dict(scope=s,split=ax,leaves=leaves,closed=True)


if __name__=='__main__':print(json.dumps(check()))
