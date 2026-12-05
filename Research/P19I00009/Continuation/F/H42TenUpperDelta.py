"""Four further exact lower-height cuts for the h42 primary ten."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42OrdinaryResidual as K

def check():
    K.H.setup();r=K.seed(42);p=K.H.F.P;q=854308671269;assert 10 in K.H.F.E.split(r,p);r[p]=10;s=[12,42,p,10];cut=[12,13,14,16];assert set(cut)<=set(K.H.F.E.split(r,q));kids=[K.Z.close_leaf({**r,q:e},s+[q,e],(*K.H.F.HINTS,11,2663,q)) for e in cut];assert all(v['closed'] for v in kids);return dict(scope=s,owner=q,closed=cut,leaves=kids)

if __name__=='__main__':print(json.dumps(check()))
