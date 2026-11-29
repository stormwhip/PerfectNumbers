"""Independent proof of every claimed full first fiber: no applicant code imported.
Usage: python -I -S -B BatchAudit.py [packet paths ...]; default glob selects all positive packets.
Use t-power Teichmueller lifts instead of Newton; no presumed absence of losses.
"""
from fractions import Fraction
from functools import cache
from pathlib import Path
from math import gcd,isqrt,prod,lcm
import json,sys
PARENT=Path(__file__).resolve().parent.parent;B=10**2400
ORDER=(19,7,11,31,13,3,5,17)
raw=json.loads((PARENT/'PivotInputs.json').read_bytes());C=raw['pratt']
assert __debug__ and 3**5099>B
@cache
def prime(n):
    if n<10000:return n>1 and all(n%k for k in range(2,isqrt(n)+1))
    g,fs=C[str(n)];ps=[int(p) for p,_ in fs]
    return all(a>=1 and prime(p) for (_,a),p in zip(fs,ps)) and prod(int(p)**a for p,a in fs)==n-1 and pow(g,n-1,n)==1 and all(gcd(pow(g,(n-1)//p,n)-1,n)==1 for p in ps)

def val(x,p):
    k=0
    while x%p==0:k+=1;x//=p
    return k

def gsum(x,h):return (x**(h+1)-1)//(x-1)

def losses(t,d,w,ban):
    os=[o for o in range(3,5101,2) if (t-1)%o==0];assert all(w<=o-1 for o in os)
    fac=[u for u in range(2,t) if (t-1)%u==0 and prime(u)] if t<10000 else [int(q) for q,_ in C[str(t)][1]]
    g=next(a for a in range(2,2000) if all(pow(a,(t-1)//u,t)!=1 for u in fac));L={};M=t**(w*d)
    for o in os:
        h=o-1;x=pow(g,(t-1)//o,t);base=[pow(x,k,t) for k in range(1,o) if gcd(k,o)==1];m=t
        for j in range(1,d+1):
            if not base:break
            nxt=[];last=(m.bit_length()-1)*h>=min(M,B+1).bit_length() or m**h>=min(M,B+1)
            for r in base:
                if (r.bit_length()-1)*h>=min(M,B+1).bit_length():continue
                power=r**h
                if power>=M or power>B:continue
                v=j
                if last:
                    while v<d and pow(r,o,t**(v+1))==1:v+=1
                if not last:nxt.append(pow(r,t,m*t)) # t=1 mod o; raises one Teichmueller depth.
                if r<3 or not r%2 or power>=t**(w*v): continue
                a=isqrt(r)
                if a*a!=r:a=r
                elif a%4!=1:continue
                if a in ban or any(a%s==0 and a!=s for s in (3,5,7,11,13,17,19,23,29,31,37)) or pow(2,a-1,a)!=1:continue
                L[r]=max(L.get(r,0),v) # a residue mod t has one exact order
            m*=t;base=nxt
    return [(r,next(o-1 for o in os if pow(r,o,t)==1 and all(pow(r,k,t)!=1 for k in range(1,o) if o%k==0)),j) for r,j in L.items()]

@cache
def cyclo(x,n):
    return (x**n-1)//prod(cyclo(x,k) for k in range(1,n) if n%k==0)

def material(p,e,t,f):
    blocks=[]
    for x,h in ((p,e),(t,f)):
        for n in range(2,h+2):
            if (h+1)%n:continue
            z=cyclo(x,n)
            for s in (p,t):z//=s**val(z,s)
            if z>1:blocks.append((z,n,x))
    D=prod(z for z,n,x in blocks);A=gsum(p,e)*gsum(t,f);assert D==A//(p**val(A,p)*t**val(A,t));return blocks,D

def may_divide(z,n,m,Q):
    if z<Q:return False
    if n>=Q:return True
    # q=1 mod lcm(4,n), q=-1 mod m; since m is odd prime power,
    # a nontrivial gcd of the two moduli makes CRT impossible.
    s=lcm(4,n)
    if gcd(m,s)!=1:return False
    r=1+s*((-2*pow(s,-1,m))%m);mod=m*s
    q0=r+mod*max(0,-((r-Q)//mod)); c=z*pow(r,-1,mod)%mod or mod
    if q0*(c+mod)<=z:return True
    return c*q0<=z and z%c==0 and z//c%mod==r

def check_file(path):
    packet=json.loads(path.read_bytes());p,e=packet['key'];t=packet['pivot'];w=packet['weight'];fs=[int(f) for f,v in packet['fibers'].items() if v['remaining']==[[],[]]]
    if not fs:return 0
    assert e%2==0 and e>0 and p in ORDER and p!=t and prime(p) and prime(t) and w>0
    assert t>5100 or (3**(t-1)>=t**w and 3**(2*t-6)>=t**w)
    a=val(gsum(p,e),t);assert a>0
    L=losses(t,max(fs)-a,w,set(ORDER[:ORDER.index(p)])|{p,t})
    for f in fs:
        assert f>=a and f%2==0;d=f-a;F=prod((max(1,Fraction(t**(w*min(j,d)),r**h)) for r,h,j in L),start=Fraction(1));X=p**e*t**f;blocks,D=material(p,e,t,f)
        for i in range(d+1):
            m=t**i;Q=max(5,2*m-1)
            for alpha in (1,5):
                if X*(Q**alpha if i else Q)*t**(w*(d-i))*F.denominator>B*F.numerator:continue
                if X*D*t**((w-1)*(d-i))*F.denominator>B*p**e*F.numerator:continue # separate odd-output charge
                if X*Q**alpha>B:continue
                for z,n,x in blocks:
                    if alpha==1 and X*(D//z)*Q>B:continue
                    assert not may_divide(z,n,m,Q),('inner',p,e,f,i,alpha)
                if X*D*Q**alpha>B:continue
                assert i and alpha==1,('outer',p,e,f,i,alpha)
                for j in range(d-i+1):
                    y=t**j;Z=y*m
                    if 2*X*Q**2*y*t**(w*(d-i-j))*F.denominator>3*B*F.numerator:continue
                    V=2*X*D*Q*Q*y
                    assert V>3*B
                    for z,n,x in blocks:
                        # K contains all prime powers of other supported on z.
                        other=D//z;u=other
                        while (g:=gcd(u,z))!=1:u//=g
                        K=other//u
                        if V>3*B*K*z:continue
                        assert x==t
                        W=t**(n*((i+j)//n+1));assert W% (Z*t)==0 and W%z==1%z
                        assert X*D*Q*Z*min(W,Q)>=B*K*W*(W//Z+4),('backedge',p,e,f,i,j)
    print((p,e),'PASS',len(fs),'fibers',fs,flush=True);return len(fs)

if __name__=='__main__':print('Complete fibers verified',sum(check_file(p) for p in (map(Path,sys.argv[1:]) if len(sys.argv)>1 else sorted((PARENT/'Pivots').glob('[0-9]*.json')))))
