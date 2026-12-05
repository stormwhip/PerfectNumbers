"""Rebuild h30 live scopes using H30Deep and authenticate new supplier axes."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import FactorAxes as A
from Close22 import close_leaf,exact_split
from H26 import registry,E,O
import H30Deep as D
from H66FreeAxis import FS as J2_CHILD

J8=(3,3,7,18253,21621577,3531409562053,3587092867253703308779,20987761536210787157316952758752753941)
J14=(3,7,31,41,571,1291,32251,21621577,954221,33306941,3531409562053,1973499616798736848621,8967195732394154527563421320446213738039171822219873450489031975074336824101241)
PATHS=[[(D.A,1),(D.P,2),(D.J,12)],[(D.A,2),(D.Q,1),(D.K,2),(D.L2,4)],
       *[[(D.A,2),(D.Q,6),(D.P,e)] for e in [4,6]],*[[ (D.A,12),(D.P,2),(D.J,e)] for e in [2,4,8,12,14]]]


def setup(i):
    rows=D.X.setup();base=O.owner_registry();ec=registry((HERE/'H30ResidualPrimes.json',HERE/'H66FreePrimes.json'))
    O.owner_registry=lambda:lambda p:base(p) or ec(p) or (str(p) in A.PRIME_BOOK and A.verify_prime(p,A.PRIME_BOOK,base))
    hints=[*D.B.BASE,*D.X.ROOT];scope=[12,30]
    for p,e in PATHS[i]:
        assert e in E.split(rows,p);rows[p]=e;scope.extend((p,e));fs=D.F.get(p,{}).get(e,())
        assert A.R.C.sigma(p,e)%prod(fs)==0 and all(O.owner_registry()(q) for q in fs)
        hints.extend(fs)
    assert A.R.C.sigma(D.J,8)==prod(J8) and A.R.C.sigma(D.J,14)==prod(J14)
    hints.extend((*J8,*J14,127,18974257,185181981979,A.H26_SIX_OWNER,405041871821,16673444803009,*[q for fs in J2_CHILD.values() for q in fs]))
    assert all(O.owner_registry()(q) for q in hints)
    return rows,scope,hints


def check(i):
    r,s,h=setup(i);p,dom={3:(A.H26_SIX_OWNER,[2,4,6]),6:(J8[-1],[1,2,4,5,6,8]),8:(J14[-1],[1,2])}[i]
    ax=exact_split(r,p,dom);leaves=[]
    for e in dom:
        path=s+[p,e];w={**r,p:e}
        if i==3 and e==2:
            from H26LowerAxes import CASES
            fs=CASES['six2'][-1];q=fs[-1];old=O.owner_registry();ec=registry((HERE/'H26LowerPrimes.json',))
            O.owner_registry=lambda:lambda t:old(t) or ec(t)
            assert prod(fs)==A.R.C.sigma(p,2) and all(O.owner_registry()(t) for t in fs)
            sub=exact_split(w,q,[2,4]);kids=[close_leaf({**w,q:j},path+[q,j],(*h,*fs)) for j in sub['spectrum']]
            assert all(x['closed'] for x in kids);leaves.append(dict(scope=path,closed=True,split=sub,children=kids))
        else:leaves.append(close_leaf(w,path,h))
    assert all(v['closed'] for v in leaves)
    return dict(scope=s,split=ax,leaves=leaves,closed=True)


if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
