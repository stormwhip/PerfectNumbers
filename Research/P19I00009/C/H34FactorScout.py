"""Emit only h34's 112-digit anonymous Phi_35(S) factor-search input."""
from math import prod
from pathlib import Path
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from Interior34 import FIX, S, R, O, ratio_data, HINTS, parts


def block():
    assert __debug__ and O.owner_registry()(S)
    # Named bases must be exactly the same set as in Interior34/Exterior34.
    _,D,_,_,_,owners,_,_=ratio_data(FIX,HINTS)
    z=next(z for p,i,z in parts(owners,D) if p==S and i==35)
    assert len(str(z))==112
    return z

FACTORS=(15541,27878106104731,16749292706988738331,58624563258266727121,
         2692552664512746109881957692292956899081101365234407861)


def authenticate():
    n=block()
    reg=R.load_registry(C/'H34OwnerRegistry.json')
    assert prod(FACTORS)==n and all(reg(p) for p in FACTORS)
    return FACTORS,reg

if __name__=='__main__':
    if '--check' in sys.argv:
        factors,_=authenticate();print(factors)
    else:print(block())
