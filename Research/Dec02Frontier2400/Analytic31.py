"""Exact reductions for the hard c=11 non-square window at Q=10^583."""
import json
import sys
from pathlib import Path
from VerifyThirtyOne import v


def ceil_div(x,y):return -(-x//y)


def pell_value(r,d):
    return sum(r**i for i in range(d))


def lift_roots(p,count,d):
    def eval_mod(r,mod):
        value = 1
        for _ in range(d-1):
            value = (value*r+1)%mod
        return (value+1)%mod
    roots=[r for r in range(p) if eval_mod(r,p)==0]
    residual_slopes={r:sum(i*pow(r,i-1,p) for i in range(1,d))%p for r in roots}
    assert all(residual_slopes.values())
    m=p
    for _ in range(1,count):
        roots=[r + m*((-eval_mod(r,m*p)//m)*pow(residual_slopes[r%p],-1,p)%p) for r in roots]
        m*=p
        assert all(eval_mod(r,m)==0 for r in roots)
    return m,roots


def prove():
    Q=10**583
    v.census_squarefree_upgraded(Q)
    from PowerCofactor import A,C,L,R,K,X,phi
    w=[]
    for h in range(2,6000,2):
        if R**h*Q*X>v.B:
            break
        if h<11:
            continue
        for d in range(3,h+2,2):
            if (h+1)%d:
                continue
            r=max(R,v.iroot(Q-1,phi(d)))
            if r**11*R<=A and L*Q*K*R**2*r**(h-11)<=v.B:
                w.append((h,d,r))
    assert len(w)==1 and w[0][:2]==(18,19)
    h,d,lower=w[0]
    upper=min(v.iroot(v.B//(L*Q*K*R**2),h-11),v.iroot(A//R,11))
    assert lower<=upper and (upper+1)**18<39*Q and (R+1)**18<2*R**18
    # q divides Phi_19(r). Its cofactor is <39, and cannot contain 19
    # because sigma(r^18)|2N and 19 is forbidden. Hence it is exactly 1.
    caps=[]
    for p, exponent in [(31,30),(3229,14)]:
        m,res=lift_roots(p,exponent,d)
        assert all(lo + m*ceil_div(lower-lo,m) > upper for lo in res)
        caps.append(dict(prime=p,exponent=exponent,modulus=str(m),roots=list(map(str,res))))
    denominator=31**29*3229**13
    assert X*Q**3>4*denominator*v.B
    max_kernel=v.B//(L*Q*K*R*lower**7)
    assert R<=max_kernel<R*R
    return dict(q_threshold=str(Q),c=11,h=h,d=d,r_bounds=[str(lower),str(upper)],max_kernel=max_kernel,return_caps=caps,
                lower_bound_floor=len(str((X*Q**3)//(4*denominator)))-1)


if __name__=='__main__':
    if not __debug__:raise SystemExit('Do not disable proof assertions')
    sys.set_int_max_str_digits(0)
    print(json.dumps(prove(),indent=2))
