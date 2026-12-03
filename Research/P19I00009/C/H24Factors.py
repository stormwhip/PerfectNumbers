"""Authenticate the full secondary sigma factorization for original f18.h24."""
from math import prod
from pathlib import Path
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parent/'D'))
from Survey import R,O

S=R.SECOND[18]; T=R.T
FACTORS=(11,251,491,3571,12251,12611,3209201,13299301,106257924401,
         77597359095459551,4352213479400770817909729422844732897758883974637251)
COFACTOR=477251469619852026329474004785202803215195446842905519099292734692865010019895451388001


def authenticate():
    assert __debug__
    reg=R.load_registry(C/'H24OwnerRegistry.json')
    assert reg(S) and all(reg(r) for r in FACTORS)
    assert prod(FACTORS[-4:])==COFACTOR
    assert prod(FACTORS)==R.C.sigma(S,24)
    return FACTORS,reg

if __name__=='__main__':print(authenticate()[0])
