"""Finish the primary and secondary double square in (12,28)."""
from pathlib import Path
from math import prod
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H28SquareAxis import A,H,setup


def check():
    rows,sp,hints,_,_=setup()
    assert 2 in sp['spectrum']
    rows[H.Q]=2
    scope=[12,28,H.P,2,H.Q,2]; p=A.H28_OWNER
    axis=A.exact_split(rows,p,list(range(2,15,2)))
    leaves=[]
    for e in axis['spectrum']:
        w={**rows,p:e}; path=scope+[p,e]
        if e in (2,4):
            fs=A.H28_SQUARE_FACTORS if e==2 else (497771,A.H28_FOURTH_FACTOR,A.H28_FOURTH_OWNER)
            assert H.R.C.sigma(p,e)%prod(fs)==0 and all(H.O.owner_registry()(q) for q in fs)
            q=fs[-1]; domain=[1,2,4,5,6,8] if e==2 else [1,2,4]
            sub=A.exact_split(w,q,domain)
            children=[A.close_leaf({**w,q:b},path+[q,b],(*hints,*fs)) for b in domain]
            assert all(x['closed'] for x in children)
            leaf=dict(scope=path,split=sub,children=children,closed=True)
        else: leaf=A.close_leaf(w,path,hints)
        leaves.append(leaf)
    assert all(x['closed'] for x in leaves)
    return dict(scope=scope,split=axis,leaves=leaves,closed=True)


if __name__=='__main__':print(json.dumps(check()))
