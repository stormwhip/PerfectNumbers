"""Small anonymous-source DP: track combined 3 and T deficits without double counting."""
from fractions import Fraction
from math import gcd
from H1AbundanceGuard import guard


def optional_cap(rows, caps, T, L):
    """At each exact return vector, the normalization denominator is common."""
    tj=[T**(4*j) for j in range(caps[0]+1)]
    la=[L**(4*a) for a in range(caps[1]+1)]
    best={(0,0):1}
    for col in rows:
        if not col:
            continue
        new=best.copy()
        for (j,a),c in col.items():
            assert 0<=j<=caps[0] and 0<=a<=caps[1] and 0<c<1 and (j or a)
            m=c*tj[j]*la[a]
            assert m.denominator==1
            m=m.numerator
            for (k,b),y in best.items():
                if j+k<=caps[0] and a+b<=caps[1]:
                    at=(j+k,a+b);z=m*y
                    if at not in new or new[at]>z:new[at]=z
        best=new
    return {(j,a):Fraction(c,tj[j]*la[a]) for (j,a),c in best.items()}


def anonymous(P, fixed, bans, L, X, D, U, parity, gaps, J, A, ps, with_base=False, extra_guard=None):
    """Only negative-cost rows must be included; omit positive-cost rows."""
    m=tuple(q**(h+1) for q,h in gaps.items())
    ts=P.possible_t_bases(P.outer_capacity(),P.D0)
    if A:ts|=P.square_residues(L,P.outer_capacity(),P.D0)
    small={q for q in ps if q<L and q%3==1}
    norm=lambda c,j,a: Fraction(c*c,P.T**(4*j)*L**(4*a))
    ok=guard(P,fixed,parity) if extra_guard is None else extra_guard
    for p in sorted((ts|small) - fixed.keys() - parity.keys() - set(bans)):
        cap=U if gcd(p,D)==1 else P.B//X
        z={}
        if p in ts:
            for c,j,a in P.columns(p,2,cap,gaps,(J,A),bans):
                if j:
                    k=norm(c,j,a)
                    if k<z.get((j,a),1) and ok(p,P.val(c,p)):
                        z[j,a]=k
        if p in small:
            assert gcd(p,D)==1
            den=p-1; u=1
            for a in range(1,A+1):
                u*=3; c=p**(u-1); k=norm(c,0,a)
                if c>cap or k>=1:break
                sig=lambda q: (pow(p,u,q*den)-1)%(q*den)//den
                if ok(p,u-1) and all(sig(q) for q in (*m,*bans)):z[0,a]=k
        yield (p,z) if with_base else z


def combined(named, discounted, J, A):
    """Both inputs have exact consumption vectors, with nonnegative components."""
    envelope=[[Fraction(1) for _ in range(A+1)] for _ in range(J+1)]
    for j in range(J+1):
        for a in range(A+1):
            x=discounted.get((j,a),Fraction(1))
            if j: x=min(x,envelope[j-1][a])
            if a: x=min(x,envelope[j][a-1])
            envelope[j][a]=x
    return min((x*envelope[J-v[0]][A-v[1]] for v,x in named.items()),default=None)
