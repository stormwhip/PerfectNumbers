"""Prepare an independent arithmetic CRT interval join, then verify divisibility."""
from math import gcd,prod
from subprocess import run,PIPE


def fast(Z,ell,a,c,lower,upper,primes,binary,groups,extra,timeout=900):
    if lower>upper:return dict(excluded=True,candidates=0,tested=0)
    assert groups[0][0]==2*ell and len(groups)==2 and groups[1]
    all_t=[t for g in groups for t in g]+extra
    assert len(all_t)==len(set(all_t)) and set(all_t)-{2*ell}<=set(primes)
    def residues(t):
        if t==2*ell:return [1]
        assert gcd(Z,t)==1 and t!=ell and gcd(t-1,c)>1
        k=(t-1)//gcd(t-1,c)
        return [x for x in range(1,t) if pow(Z*pow(x,-a,t)%t,k,t)==1]
    def make(g):
        M=1;ls=[0]
        for t in g:
            opts=residues(t);inv=pow(M,-1,t)
            ls=[r+M*((x-r)*inv%t) for r in ls for x in opts];M*=t
        return M,ls
    m1,xs=make(groups[0]);m2,ys=make(groups[1]);m=m1*m2;assert 0<=lower<=upper<m<2**126
    w1=m2*pow(m2,-1,m1);w2=m1*pow(m1,-1,m2)
    parts=[str(x) for x in (m,lower,upper,len(xs),len(ys),len(extra))]
    for t in extra:
        r=residues(t);parts.extend(map(str,(t,len(r),*r)))
    parts.extend(str(y*w2%m) for y in ys);parts.extend(str(x*w1%m) for x in xs)
    rc=run([str(binary)],input=' '.join(parts),encoding='ascii',stdout=PIPE,check=True,timeout=timeout)
    *hits,last=rc.stdout.splitlines();tag,count,tested=last.split();assert tag=='COMPLETE' and int(tested)==len(hits)
    for s in hits:
        y=int(s);assert lower<=y<=upper and y%(2*ell)==1
        if Z%(y**a)==0:return dict(excluded=False,divisor=y)
    return dict(excluded=True,candidates=int(count),tested=int(tested),groups=groups,extra=extra)
