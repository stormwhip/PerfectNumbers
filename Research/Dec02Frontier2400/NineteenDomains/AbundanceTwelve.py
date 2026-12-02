"""Factor-free ordinary outside-square abundance closure in (19,46), q^12."""
from FrozenCore import *
from math import gcd, isqrt
from fractions import Fraction as F

sys.path.insert(0,str(R/'Night2400/B'))
from Balance import lower
q = O.q
X=19**46 * q**12
Z=C.sigma(q,12)
ROUGH=10**6
FLOOR=ROUGH+1


def check_rough():
    assert C.sigma(19,46)==q
    # Any prime dividing Phi13(q) is 13 or 1 mod 26. The primality of q
    # is inherited/replayed separately; this roughness test needs none.
    assert Z%2 and Z%13 and Z%19 and Z%q and gcd(Z,q-1)==1
    checks=(ROUGH-1)//26
    assert all(Z%(1+26*k) for k in range(1,checks+1))
    return checks


def setup():
    k=0; power=FLOOR
    while power<=Z:
        k+=1;power*=FLOOR
    assert FLOOR**k<=Z<FLOOR**(k+1)
    ax=F(C.sigma(19,46)*C.sigma(q,12),X)
    return ax, F(FLOOR,FLOOR-1)**k


def tries(a,j,limit):
    m=19**a*q**j;ell=2*m-1
    # Internal case: the forced r makes t=r^(h-c), whose exact valuation
    # consumption is separate from any ordinary prime outside X·Z.
    t=max(F(1),lower(q,13,j,ell,12)); cap=int(F(B,X*Z*ell)/t)
    # External emitter can't occur for these levels if its mandatory mass
    # alone exceeds the total budget; don't compress its branch otherwise.
    external_possible=X*Z*ell*((2*ell+2)//3)<=B
    if external_possible or cap>limit:
        return None
    ax,az=setup();au=ax*az*F(ell+1,ell)
    witnesses=[];tested=0
    for e in range(1,isqrt(cap)+1,2):
        if gcd(e,X*Z)>1:continue
        n=e*e
        if n==1:I=F(1)
        else:
            s=1;z=n
            for p in range(3,isqrt(z)+1,2):
                if p*p>z:break
                if z%p==0:
                    pe=1
                    while z%p==0:pe*=p;z//=p
                    s*=(pe*p-1)//(p-1)
            if z>1:s*=z+1
            I=F(s,n)
        tested+=1
        if ax*I<=2<=au*I:
            witnesses.append(n)
    return cap,tested,witnesses


def main():
    raw=check_rough(); levels=[(a,j) for j in range(6,11) for a in range(7 if j==6 else 0, 41 if j==10 else 47)]
    assert len(levels)==222
    out={}
    for a,j in levels:
        got=tries(a,j,10**8)
        if got:
            cap,n,w=got
            out[f'{a},{j}']=[cap,n,w]
            print(a,j,'cap',cap,'tested',n,'surviving outside squares',w,flush=True)
    print('rough progression checked:',raw,'closed levels:',[k for k,(a,b,c) in out.items() if not c],flush=True)

if __name__=='__main__':main()
