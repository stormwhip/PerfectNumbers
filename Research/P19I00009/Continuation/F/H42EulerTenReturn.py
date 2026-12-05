"""No factorization of the large Phi_11 cofactor needed: use another paid owner."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42EulerResidual as Z


def check():
    r,s,h,p=Z.setup(2);assert 10 in Z.H.F.E.split(r,p);r[p]=10;s += [p,10];q=854308671269
    ax=Z.exact_split(r,q,list(range(2,31,2)));kids=[Z.close_leaf({**r,q:e},s+[q,e],(*h,23,q)) for e in ax['spectrum']]
    assert all(v['closed'] for v in kids);return dict(scope=s,split=ax,leaves=kids,closed=True)


if __name__=='__main__':print(json.dumps(check()))
