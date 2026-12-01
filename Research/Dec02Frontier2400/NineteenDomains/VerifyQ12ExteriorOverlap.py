"""Cold replay outside-only q^12 with one overlap-safe complete multiplier cap."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyQ12Exterior31 import *


def precise_overlap(pi,T,quot,ff):
    for r,e in ff:
        strip=r**(e+e%2);lim=quot//(T//strip)
        # For this overlapping r, both bounds and exponent parity are necessary.
        low=(2*pi)//3
        if lim<=low:continue
        lo,hi=0,low.bit_length()+1
        while lo+1<hi:
            m=(lo+hi)//2
            if r**(2*m)<=low:lo=m
            else:hi=m
        h=max(e+e%2,2*hi);s=r**h;p=r*r
        while s<=lim:
            assert (s*r-1)//(r-1)%pi,('potential overlap emitter',r,h)
            s*=p;h+=2


def cap(a,j,R):
    m=19**a*q**j
    def ok(t):return X*Z*R*(2*m*t-1)**2*t<3*B
    l,h=0,ecap(a,j,R)+1
    while l+1<h:
        t=(l+h)//2
        if ok(t):l=t
        else:h=t
    assert l==0 or ok(l)
    assert not ok(l+1)
    return l


def exact_row(a,j,R,t,M):
    pi=M*t-1
    ff=fac(t);assert prod(r**e for r,e in ff)==t and all(pc.prime64(r) for r,e in ff)
    T=prod(r**(e+e%2) for r,e in ff);quot=B//(X*Z*R*pi)
    precise_overlap(pi,T,quot,ff)
    U=quot//T;low=(2*pi)//3
    if U<=low:return 0
    assert not possible_emitters(pi,low,U,R),('disjoint emitter possible',a,j,t)
    return 1


def replay(a,j,R,workers,scanner,bounded):
    u=cap(a,j,R);m=19**a*q**j;assert 1<=u<ecap(a,j,R)<R<q
    print('exact outside multiplier cap',(a,j),u,flush=True)
    v,s=scan(a,j,u,str(Path(scanner).resolve()),workers,bounded)
    print('PASS exact whole multiplier scan',(a,j),dict(s),flush=True)
    n=0
    for t in v:
        if bounded and time()>CUT-2:raise RuntimeError('07:20 Beijing cutoff')
        n+=exact_row(a,j,R,t,2*m)
    print('PASS exact outside ordinary emitter only',(a,j),'full root rows',n,flush=True)

if __name__=='__main__':
    assert __debug__ and isqrt(Z)**2!=Z
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--level',type=int,required=True,choices=(27,28,29,30,31));p.add_argument('--workers',type=int,default=1);p.add_argument('--scanner',required=True);p.add_argument('--run-bound',action='store_true');z=p.parse_args();assert 1<=z.workers<=3
    replay(z.level,7,LIMITS[14]+1,z.workers,z.scanner,z.run_bound)
