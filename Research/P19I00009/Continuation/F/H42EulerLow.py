"""Exact complement inside the h42 primary-one, secondary-square branch."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42EulerResidual as Z


def check():
    r,s,h,p=Z.setup(2);ax=Z.exact_split(r,p,list(range(2,41,2)));cut=[4,*range(12,41,2)]
    leaves=[Z.close_leaf({**r,p:e},s+[p,e],h) for e in cut];assert all(v['closed'] for v in leaves)
    q=460052227060369;fs=(3,1499953789,q);assert prod(fs)==Z.H.F.R.C.sigma(p,2) and all(Z.H.O.owner_registry()(t) for t in fs)
    w={**r,p:2};path=s+[p,2];sub=Z.exact_split(w,q,list(range(2,33,2)));c=list(range(8,33,2));kids=[Z.close_leaf({**w,q:e},path+[q,e],(*h,*fs)) for e in c];assert all(k['closed'] for k in kids)
    return dict(scope=s,split=ax,closed=cut,leaves=leaves,second=dict(scope=path,split=sub,closed=c,leaves=kids))


if __name__=='__main__':print(json.dumps(check()))
