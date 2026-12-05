"""Generalized exact linear cofactor sieve for free quadratic emitters."""
from math import prod
from H16SixQuadratic import fs


def sieve(d,free,w):
    v,e,l,u,s,q0=w;assert e>=2 and e%2==0 and l<u
    ts=d['ts'];pw=d['pw'];H=prod(r[k] for r,k in zip(pw,v));assert s==H
    sigma=lambda r:(r**(e+1)-1)//(r-1)
    assert sigma(l)%H==0
    n=1+(u-l)//s;out=[];z0=sigma(l)//H;zu=sigma(u)//H
    # Horner evaluation of sigma_e'(l) modulo H avoids large intermediate powers.
    a0=0
    for j in range(e,0,-1):a0=(a0*l+j)%H
    for ids,oth,j,k,lo,hi in free:
        if oth!=(v[0],*v[2:]) or not j<=v[1]<k:continue
        M=prod(r[min(a,b)] for r,a,b in zip(pw,v,ids));assert H%M==0
        qlo=max(lo,q0);cm=zu//qlo
        # Add known q <= hi to the cofactor lower bound in this box.
        cl=(z0+hi-1)//hi
        if cm<cl:continue
        # Since q=-1 mod M, c ≡ -Z(l+H*t) = -z0-a0*t mod M.
        # If c-range spans every residue there is no pruning.
        if cm-cl>=M-1:out.append((M,cl,cm,n));continue
        a,b=-a0,-z0-cl
        count=fs(n,M,a,b)-fs(n,M,a,b-cm+cl-1)
        assert 0<=count<=n
        if count:out.append((M,cl,cm,count))
    return out
