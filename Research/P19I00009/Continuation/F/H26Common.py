"""Factor Phi_27(130027), compulsory across the entire h26 cell."""
from math import prod
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H26LowerAxes as D
A=D.A
C=25958850469752537310073559634216717897834473395192746299584905312022821360183
COMMON=(3,1449429361360993,C)


def setup(case):
    if case=='two':
        _,h=A.H26Banks.setup();p=A.H26Banks.P
        r={**A.H26Banks.seed(26),p:2};s=[12,26,p,2]
    else:r,s,h,_=D.setup(case)
    old=A.O.owner_registry(); rg=D.registry((HERE/'H26CommonPrime.json',));A.O.owner_registry=lambda:lambda q:old(q) or rg(q)
    assert all(A.O.owner_registry()(q) for q in COMMON)
    t=130027;assert t in r and r[t]==26 and t**18+t**9+1==prod(COMMON) and A.R.C.sigma(t,26)%prod(COMMON)==0
    return r,s,(*h,*COMMON)


def check():
    r,s,h=setup('two');axis=A.exact_split(r,C,[2,4,6]);leaves=[]
    q=(C*C+C+1)//3
    reg=A.O.owner_registry(); ec=D.registry((HERE/'H26CommonSquarePrime.json',))
    A.O.owner_registry=lambda:lambda x:reg(x) or ec(x)
    assert ec(q) and 3*q==A.R.C.sigma(C,2)
    for e in axis['spectrum']:
        w={**r,C:e};path=s+[C,e]
        if e==2:
            child=A.exact_split(w,q,[2]);leaf=A.close_leaf({**w,q:2},path+[q,2],(*h,q))
            assert leaf['closed']
            leaves.append(dict(scope=path,split=child,children=[leaf],closed=True))
        else:leaves.append(A.close_leaf(w,path,h))
    assert all(x['closed'] for x in leaves)
    return dict(scope=s,split=axis,leaves=leaves,closed=True)


if __name__=='__main__':
    import json
    print(json.dumps(check()))
