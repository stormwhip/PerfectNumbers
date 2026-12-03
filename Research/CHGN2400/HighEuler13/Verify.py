"""Sparse high-Euler exclusion for both exact root-13 keys, with ablations."""
from fractions import Fraction
import gzip
import json
from math import gcd,isqrt,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
P=13
B=10**2400
U=2771
BAN={7,11,19,31}
CAP={612:163,618:165}


def require(ok,reason):
    if not ok:raise ValueError(reason)


def roots_exact(o):
    return [x for x in range(1,P) if pow(x,o,P)==1 and all(pow(x,k,P)!=1 for k in range(1,o))]


def lifts(o,limit):
    r=roots_exact(o);m=P
    require(len(r)=={2:1,3:2,6:2}[o], 'unexpected subgroup roots')
    for b in range(1,limit+1):
        yield b,m,r
        nm=P*m
        new=[x+k*m for x in r for k in range(P) if pow(x+k*m,o,nm)==1]
        require(len(new)==len(r),'non-simple root or missed lift')
        r,m=new,nm


def residues(roots,m,M):
    require(gcd(m,M)==1,'CRT unit')
    return [x+m*((1-x)*pow(m,-1,M)%M) for x in roots]


def ceiling_paid_c(A,r):
    require(r>1,'nontrivial lower representative required')
    c=0;paid=1
    while paid*r<=A:paid*=r;c+=1
    return c


def price_proof():
    # An ordinary cubic base spending less than 13^(2t) on r² must be
    # its least positive cubic root modulo 13^t. Recognize only safe fails.
    loss={}
    for t,m,roots in lifts(3,618):
        for r in roots:
            if r>=3 and r%2 and r not in BAN and all(r==d or r%d for d in range(3,80,2)):
                if pow(2,r-1,r)==1:loss[r]=max(loss.get(r,Fraction(1)),Fraction(m*m,r*r))
    require(len(loss)==7 and prod(loss.values())<U,'invalid outside ordinary loss allowance')
    require(3**(P**4-1)>B,'length cutoff for all rows')
    # Order one only spends the index. At positive primitive order,
    # h>=o*13^k-1 and the index is paid without reusing h=2 or h=5.
    for k in range(1,4):
        require(3**(P**k-1)>=P**(2*k),'order-one shift price')
        require(3**(3*(P**k-1))>=P**(2*k),'ordinary cubic shift price')
        for o in (2,3,6):
            require(3**(o*P**k-6)>=P**(2*k),'nonlinear Euler shift price')
    # alpha+1=2 mod 4 permits only order 2,3,6 beyond order one.
    # If q^5 cannot pay the primitive depth, q must be a least residue.
    for o in (2,3,6):
        for t,m,roots in lifts(o,618):
            for q in roots:
                if q>=5 and q%4==1 and q not in BAN and q**5<m*m:
                    require(pow(2,q-1,q)!=1,'unpaid high exterior Euler primitive depth')


def cold_cubic_caps():
    sys.path.insert(0,str(BASE))
    sys.path.insert(0,str(BASE/'Repeated612'))
    sys.path.insert(0,str(BASE/'Followup'))
    from VerifyLadder import load,verify_record as check612
    rec=load(BASE/'Repeated612'/'Certificate.json.gz')
    for m,b in ((1,164),(2,90)):
        rs=[r for r in rec if r['multiplicity']==m]
        require(len(rs)==1 and check612(rs[0])[:2]==(m,b),'missing cubic 612 bound')
    from VerifyRepeated import verify_record as check_repeated618
    with gzip.open(BASE/'Followup'/'Repeated.json.gz','rt',encoding='ascii') as f: sq=json.load(f)
    require(sq['version']==1 and check_repeated618(sq)[0]==90,'missing cubic 618 repeated bound')
    from Verify import case,verify_record as check618
    with gzip.open(BASE/'Certificate.json.gz','rt',encoding='ascii') as f: doc=json.load(f)
    rec=[r for r in doc['records'] if r['case']=='13,618:Z' and r['depth']==166]
    require(len(rec)==1 and case('13,618:Z',166)[0]==(P**619-1)//12,'missing cubic 618 bound')
    require(check618(rec[0])[:2]==('13,618:Z',166),'wrong cubic 618 scope')


def base_checks(e,X,A):
    ell=e+1;M=2*ell
    require(all(ell%d for d in range(2,1+isqrt(ell))) and P%ell!=1, 'cyclotomic prime-index premise')
    require(gcd(A,P)==1 and pow(A,6,P*P)!=1,'cannot designate low prime')
    require(X*(M+1)**(P**3-1)>B,'internal row could contribute index correction >=3')
    return M


def high_ordinary(e,X,A,M,cap,square_cut):
    # The designated low internal row emits at most 3. The remaining row
    # adds at most t+2, even if its length charge is already paid by A.
    require(X*A*P**(2*(e-7))>B*U,'ordinary zero primitive flow not excluded')
    holes=[]
    for t,m,rr in lifts(3,cap):
        r=min(residues(rr,m,M));c=ceiling_paid_c(A,r)
        if square_cut is not None and t>=square_cut:c=min(c,1)
        bound=X*A*r**max(0,2-c)*P**(2*max(0,e-7-t))
        if bound<=B*U:holes.append(t)
    return holes


def high_internal_euler(e,X,A,M):
    require(X*A*P**(2*(e-7))>B*U,'Euler zero primitive flow not excluded')
    count=0
    for o in (2,3,6):
        for t,m,rr in lifts(o,e):
            r=min(residues(rr,m,2*M));c=ceiling_paid_c(A,r)
            # alpha>=5; do not pay again for a length correction whose
            # exponent might already be inside A. Charge only the top-up.
            bound=X*A*r**max(0,5-c)*P**(2*max(0,e-7-t))
            require(bound>B*U, ('internal high Euler primitive window',e,o,t))
            count+=1
    require(count==3*e,'internal Euler case coverage')
    return count


def main():
    sys.set_int_max_str_digits(0)
    cold_cubic_caps();price_proof()
    for e in (612,618):
        X=P**e;A=(P*X-1)//12;M=base_checks(e,X,A)
        require(not high_ordinary(e,X,A,M,CAP[e],90),'the certified ordinary range survives')
        historical=124 if e==612 else 125
        require(not high_ordinary(e,X,A,M,CAP[e],historical),'old square-control range survives')
        no_square=high_ordinary(e,X,A,M,CAP[e],None)
        no_simple=high_ordinary(e,X,A,M,e,90)
        require(len(no_square)=={612:25,618:15}[e] and len(no_simple)=={612:331,618:313}[e],
                'ablation counts changed')
        n=high_internal_euler(e,X,A,M)
        print(f'PASS (13,{e}) with at most two A-primes: all alpha>=5 excluded; '
              f'{n} positive internal Euler order-depth rows, '
              f'{len(no_square)} ordinary depths open without square cap and '
              f'{len(no_simple)} without simple cap (only within this relaxation)',flush=True)


if __name__=='__main__':main()
