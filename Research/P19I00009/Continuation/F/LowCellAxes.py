"""Exact upper cuts on four previously unpartitioned f12 second cells."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from FactorAxes import H26Banks as K,close_leaf,exact_split
from H26 import E

# Every other compatible exponent stays open, including both endpoints.
CONFIG={2:(K.P,60,33,[17,21,25,29]),4:(10547564603406781,44,25,[14,21]),
        6:(K.P,58,32,[17,21,25,29]),40:(K.P,42,24,[])}


def check(h):
    p,hi,low,extra=CONFIG[h];_,hints=K.setup();r=K.seed(h);scope=[12,h]
    domain=[e for e in range(1,hi+1) if e%2==0 or e%4==1];ax=exact_split(r,p,domain)
    cut=sorted(set(extra)|{e for e in domain if e>=low})
    leaves=[close_leaf({**r,p:e},scope+[p,e],(*hints,10547564603406781,82903)) for e in cut]
    assert all(x['closed'] for x in leaves)
    return dict(scope=scope,split=ax,excluded=cut,remaining=sorted(set(domain)-set(cut)),leaves=leaves)


if __name__=='__main__':print(json.dumps(check(int(sys.argv[1]))))
