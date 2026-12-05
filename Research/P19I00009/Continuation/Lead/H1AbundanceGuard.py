"""An exact child-local guard before pricing anonymous return bases."""
from math import prod


def guard(P, fixed, parity):
    """Adding p^u to known compulsory support can only increase abundancy."""
    known={**fixed,**parity}
    assert len(known)==len(fixed)+len(parity)
    sx=prod(P.R.C.sigma(q,u) for q,u in known.items())
    xx=prod(q**u for q,u in known.items())
    return lambda p,u: sx*P.R.C.sigma(p,u)<=2*xx*p**u
