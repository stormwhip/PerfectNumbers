"""Small, cold f12/h54 spectrum/low-branch diagnostic; no whole-cell claim."""
import argparse,json,sys
from math import prod
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'B')]
import Roles
from Domain import BASE,E,O,R,registry,seed
from Linear import part
from Close64 import exact_split
T,S=Roles.T,Roles.S
V=R.C.valuation
L=1533581097468486062252155831669
K=39165545768153953831
F5=(41,661,10547564603406781)
F11=(23,K,L)
F55=(2861,499855621)
FL1=(2,5,434827,46826536721,7531790042701)
HINTS={*BASE,*F5,*F11,*F55,*FL1}


def root():
    assert __debug__
    reg=registry((HERE/'H54Primes.json',))
    O.owner_registry=lambda:reg
    assert all(reg(q) for q in HINTS)
    assert prod(F5)==part(S,5) and prod(F11)==part(S,11) and part(S,55)%prod(F55)==0
    assert prod(FL1)==L+1
    return seed(54)


def check_low(rows,p,e):
    rows={**rows,p:e}; X,out,D=E.state(rows)
    ts=tuple(t for t in (T,S,p) if V(out,t)<rows[t]);assert {T,S}<=set(ts)
    z=Roles.screen(rows,ts,HINTS,layer='first')
    return dict(scope=[12,54,p,e],**z)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--low',action='store_true');a=ap.parse_args()
    rows=root()
    for p,spectrum,tail in ((L,[1,2,4,5,6,8,9,10,12,13,14],31),(K,list(range(2,23,2)),47)):
        info=exact_split(rows,p,spectrum);assert info['first_unaffordable']==tail
        print(json.dumps(info),flush=True)
        if a.low and p==L:
            z=check_low(rows,p,1);assert z['closed'] and z['why']=='fixed_euler' and z['floor']==2402
            print(json.dumps(z),flush=True)
