"""Cold exact comparison of sparse exterior-linear prices at (13,612)."""
from fractions import Fraction
from math import gcd,prod
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from VerifyLadder import A,E,HERE,M,P,X,load,require,verify_record

B=10**2400
BAN={7,11,19,31}
CAP=163
U=2771
C=10**5
SHIFT=82
POWER=[P**k for k in range(2*E+1)]


def premiums():
    require(pow(A,3,P*P)!=1,'cannot force a low ordinary row')
    require(all(A%(i*M+1) for i in (1,2)) and X*(3*M+1)**(3*P**2-1)>B,
            'order-three shift can exceed one')
    require(X*(M+1)**(P**3-1)>B,'order-one shift can exceed two')
    require(X*P**(19*SHIFT)>2**19*B,'shifted row depth exceeds certified range')
    require(all(3**(P**j-1)>=P**(2*j) for j in range(1,4)) and 3**(P**4-1)>B,
            'length price insufficient')
    m=P;roots=[x for x in range(P) if (x*x+x+1)%P==0]; loss={}
    for b in range(1,E+1):
        require(len(roots)==2,'cubic classes')
        for x in roots:
            if x>=3 and x%2 and x not in BAN and all(x==d or x%d for d in range(3,80,2)):
                if pow(2,x-1,x)==1:loss[x]=max(loss.get(x,Fraction(1)),Fraction(m*m,x*x))
            if b<=CAP:
                r=x+m*((1-x)*pow(m,-1,M)%M);acc=1
                for k in range(r,min(A,C*m)+1,M*m):acc=acc*k%A
                require(gcd(acc,A)==1,'internal premium failed')
        nxt=m*P
        roots=[x+k*m for x in roots for k in range(P) if ((x+k*m)**2+(x+k*m)+1)%nxt==0]
        m=nxt
    require(len(loss)==7 and prod(loss.values())<U,'global loss cap')


def project(ladder,h):
    S=set();O=set()
    for s in range(536):
        Q=max(5,2*POWER[s]-1); T=X*A*Q
        for u in range(CAP+1):
            v=max(0,E-s-2-u)
            depth=u-int(0<u<=SHIFT)
            price=1
            for m,b in ladder.items():
                if depth>=b: price=max(price,(C*POWER[depth])**max(0,h+1-m))
            if T*price*POWER[2*v] <= B*U:
                S.add(s)
                if 2*T*Q*price*POWER[v]<=3*B*U:O.add(s)
    return S,O


def project_internal_linear(depth):
    # Internal Euler is already paid in A; only the other (ordinary) block
    # prime can send additional 13-flow, so there is no designated low-row term.
    return {s for s in range(165) if any(
        X*A*(C*POWER[u] if u>=depth else 1)*POWER[2*max(0,E-s-u)]<=B*U
        for u in range(CAP+1))}


def main():
    sys.set_int_max_str_digits(0)
    ladder={}
    for r in load(HERE/'Certificate.json.gz'):
        m,b,_=verify_record(r)
        require(m not in ladder,'duplicate multiplicity')
        ladder[m]=b
    require(ladder=={1:164,2:90,3:64,4:52},'bundled ladder mismatch')
    premiums()
    for label,test,h,lo,edge in (
        ('matched historical', {2:124},2,41,446),
        ('new square cutoff', {2:90},2,109,412),
        ('new full ladder, general ordinary row', ladder,2,109,412),
        ('new square cutoff, other row h>=4',{2:90},4,109,412),
        ('through cubic multiplicity, other row h>=4',{2:90,3:64},4,159,387),
        ('new full ladder, other row h>=4',ladder,4,183,375),
    ):
        surviving,outside=project(test,h)
        require(surviving==set(range(lo,536)) and outside==set(range(lo,edge+1)),'unexpected sparse projection')
        print(f'PASS {label}: s={lo}..535; exterior q-emitter not excluded only for {lo}..{edge}')
    require(project_internal_linear(124)==set(range(23,165)) and
            project_internal_linear(ladder[2])==set(range(57,165)), 'unexpected internal linear projection')
    print('PASS sparse internal linear: s>=57 (matched square depth 124: s>=23); upper end 164 inherited')


if __name__=='__main__':main()
