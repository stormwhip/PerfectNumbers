"""Strengthen optional-row abundance by sigma's distinct certified small owners."""
from fractions import Fraction
from math import prod


def guard(P,fixed,parity,bans,ps):
    bases={**fixed,**parity}; assert len(bases)==len(fixed)+len(parity)
    sig=P.R.C.sigma
    F=lambda p,e:Fraction(sig(p,e),p**e)
    mass=prod(F(p,e) for p,e in bases.items())
    support=tuple(q for q in ps if 2<q<3000 and q not in bases and q not in bans)
    def possible(p,u):
        y=sig(p,u); a=mass*F(p,u)
        if a>2:return False
        for q in support:
            if y%q==0:
                assert p!=q
                a*=F(q,2)
                if a>2:return False
        return True
    return possible
