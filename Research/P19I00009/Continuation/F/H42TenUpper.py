"""Partition the h42 ordinary primary-ten branch at an independent prepaid prime."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42OrdinaryResidual as K


def check():
    K.H.setup();r=K.seed(42);p=K.H.F.P;q=854308671269;s=[12,42,p,10]
    assert 10 in K.H.F.E.split(r,p);r[p]=10;ax=K.Z.exact_split(r,q,K.H.F.E.split(r,q));cut=[e for e in ax['spectrum'] if e>=17];kids=[K.Z.close_leaf({**r,q:e},s+[q,e],(*K.H.F.HINTS,11,2663,q)) for e in cut];assert all(w['closed'] for w in kids)
    return dict(scope=s,split=ax,closed=cut,leaves=kids,remaining=sorted(set(ax['spectrum'])-set(cut)))


if __name__=='__main__':print(json.dumps(check()))
