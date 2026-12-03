"""Exact joint q/P/S reciprocal sieve for internal square suppliers of an exterior Euler."""
from functools import cache
from math import gcd,isqrt
from pathlib import Path
import sys
@cache
def gpow(g):return g**78
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from EmitterOrder import primitive,root,P,S,A,C,B,X,Y,D
from NetBudget import H,valuation
from VerifyJoint import lifted

@cache
def inv(s,m):return pow(s,-1,m)
def crt(r,s,v,m):return r+s*((v-r)*inv(s,m)%m)
@cache
def inv_sp(b,pp):return pow(S**b,-1,pp)
def invbase(q0,b,pp):return inv(q0,pp)*inv_sp(b,pp)%pp
def combine(u,s,v,pp,ii):return u+s*((v-u)*ii%pp)
@cache
def residues(p,a):return (0,) if a==0 else lifted(p,3,a)

def allowed(q,M,K=140,limit=400,seven=False):
    # If h=2 then q must have order exactly 3 at the emitter, and all positive
    # 31,3229 returns are primitive cubics with no index corrections.
    if (q-1)%3:return False
    rs=primitive(q,3)
    if rs is None:return True
    ia,jb=valuation(M,P),valuation(M,S)
    from fractions import Fraction
    from FixedEuler import reserve
    scalar=Fraction(B**40*2**594,reserve(seven)*X**40*D**5*(Y//M)**78*10**(40*K)*q**40);den=scalar.denominator;rhs=scalar.numerator
    for Z,ell in ((A,269),(C,103)):
        degree=64 if seven=='five' or seven=='C5A7' and Z==C else 68 if seven else 70
        s0=2*ell*q;us=[crt(1,2*ell,u,q) for u in rs];rough=5*10**12;mid=isqrt(Z)
        # The corresponding inverse modulo q of an exact cubic root is its
        # square; carry the reciprocal of each local class through CRT rather
        # than invert hundreds of thousands of unrelated long representatives.
        zs=[Z*pow(u,-1,s0)%s0 for u in us]
        # The older 1/8 receipt can be replayed without historical filters.
        # In 1/7 mode CHGN2400/Verify.py and HighBlocks/VerifyJoint.py are
        # explicit replay dependencies: these are statements on ordinary
        # divisors of Z (NOT Euler negative-one congruences).
        bcap=min(101-jb,29 if ell==269 else 26) if seven else 101-jb
        for b in range(bcap+1):
            ss=S**b;bs=residues(S,b);sb=s0*ss;ls=[(crt(u,s0,v,ss),crt(zu,s0,Z*v*v%ss,ss)) for u,zu in zip(us,zs) for v in bs]
            for a in range(269-ia):
                pp=P**a;g=pp*ss
                if seven and a and b and 10**4*(2*ell*g)**3>Z:break
                if g>Y//M:break
                # Even when c=2, retain r^(2-c/8)>=r^(7/4), hence r^70.
                lb=max(rough,isqrt(q*g//2),P**max(0,a-2),S**max(0,b-2));period=sb*pp
                # All products positive. A binary upper avoids building g^78;
                # even a divisor in its conservative slack leaves a case open.
                bits=rhs.bit_length()-den.bit_length()+1+78*g.bit_length()
                if bits<0:continue
                ub=min(Z//rough,1<<((bits+degree-1)//degree))
                if ub<lb:continue
                ii=invbase(s0,b,pp)
                for u,zu in ls:
                    for v in residues(P,a):
                        rr=combine(u,sb,v,pp,ii);zz=combine(zu,sb,Z*v*v%pp,pp,ii)
                        # Split at sqrt(Z): preimage of the reciprocal c=Z/r
                        # is a single unit class; works also when r²|Z.
                        for ll,hh,r in [(lb,min(ub,mid),rr),((Z+ub-1)//ub,Z//max(lb,mid+1),zz)]:
                            lo=max(0,-((r-ll)//period));hi=(hh-r)//period
                            if hi-lo+1>limit:return True
                            if any(Z%(r+period*k)==0 for k in range(lo,hi+1)):return True
    return False
