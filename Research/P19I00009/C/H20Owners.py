"""Authenticate remaining h20 sigma factors; compute exact Euler branch prices."""
from pathlib import Path
from math import prod
import json
import sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parent/'D'))
from F18H20Factors import run as partial,N,PARTS,P,R
from Survey import O
from Linear import price
from BigPrime import PrimeRegistry

Q=35989637117689062617083
U=2233708923792387433596542527687
CHAINS={
    str(Q):[[Q,-229779177952,844642884,0,[13591794720874439343773,11615609082300967441724]]],
    str(U):[[U,-1270229261993365,403317129,0,[1294867270844826854519545841640,734539163625331443795480558245]],
            [5538343807342704514357,-116141205005,1976311,0,[5062701544497110243892,1201485385714842593960]]],
}


def authenticate():
    old=partial()
    reg=PrimeRegistry(CHAINS)
    assert Q*U==N and reg(Q) and reg(U)
    f=tuple(r for ps in PARTS.values() for r in ps)+(Q,U)
    assert prod(f)==int(old['sigma'])==R.C.sigma(P,20)
    return f,reg


def run():
    factors,reg=authenticate(); inherited=O.owner_registry()
    try:
        O.owner_registry=lambda:lambda p: inherited(p) or p in reg.subjects
        a,b,h,roles,peaks=price({19:30,R.T:18,P:20},factors)
    finally:O.owner_registry=inherited
    floor=lambda z:len(str(int(z)))-1
    return dict(cell=[18,20],factors=list(map(str,factors)),old=floor(a),new=floor(b),named_nonlinear=floor(h),
                roles=roles,peaks=peaks,closed=b>R.B)

if __name__=='__main__':
    assert __debug__
    sys.set_int_max_str_digits(0)
    z=run()
    if '--check' in sys.argv:assert z==json.loads((C/'H20OwnersReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
