"""Exact emitter-specific reserve for real (19,30) second cells.

Reuses Root1930 complete ordinary/nonlinear rebate coverage, but implements
linear Euler positions and emitter charging independently.
"""
from fractions import Fraction
from itertools import product
from math import gcd,prod
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Survey import H,L,O,R,residual,floor,hints,state
from PairedPrice import losses


def strip(n, bases):
    for r in bases:
        n//=r**R.C.valuation(n,r)
    return n


def ratio_data(rows, hints_:tuple):
    X,out,D=state(rows);p,t=tuple(rows)[1:3];ts=(p,t)
    caps={r:e-R.C.valuation(out,r) for r,e in rows.items()}
    ext=R.B//(X*D);g,k=(caps[s] for s in ts)
    own={r:R.C.valuation(D,r) for r in sorted(set((*O.primes(3000),*hints_))) if D%r==0}
    assert all(O.owner_registry()(r) for r in own)
    ordinary={};special={};rows_of={}
    for r,c in own.items():
        rows_of[r]=[]
        for e in range(c,ext.bit_length()+c+1):
            extra=r**(e-c)
            if extra>ext:break
            if e%2 and not (r%4==e%4==1):continue
            sig=R.C.sigma(r,e)
            v=tuple(R.C.valuation(sig,s) for s in ts)
            if any(R.C.valuation(sig,s)>j for s,j in caps.items()):continue
            W=r**e; z=Fraction(W,prod(s**(2*j) for s,j in zip(ts,v)))
            table=special if e%2 else ordinary
            table[r]=min(table.get(r,z),z)
            if e%2==0:
                C=strip(sig,(*rows,*own)); C//=gcd(C,D)
                # gcd removes only a divisor of D; an exterior prime survives.
                rows_of[r].append((v,extra,C,z))
    assert set(ordinary)==set(own), 'unsupported all-ordinary comparator'
    return X,D,ext,g,k,ordinary,special,rows_of


def price(rows, hints_=()):
    assert not any(e%2 for e in rows.values())
    X,D,ext,g,k,ordinary,special,ors=ratio_data(rows,hints_)
    p,t=tuple(rows)[1:3];Y=p**g*t**k
    excludes=tuple(set(rows)|set(ordinary))
    banal,nlin,_,_=losses(p,t,g,k,R.B//X,excludes,False)
    raw=Fraction(X*Y*Y*prod(ordinary.values()),banal)
    fixed_sigs=[strip(R.C.sigma(r,e),excludes) for r,e in rows.items()]
    old_blocks=[R.C.sigma(r,e) for r,e in rows.items()]
    est=max([1,*ordinary.values()])
    # Everyone named has an actual input at least this affordable extra mass.
    # It can be reserved simultaneously except at a named emitter or named Euler.
    named_extra={r:min(extra for _,extra,_,_ in data) for r,data in ors.items()}
    E=prod(named_extra.values())
    A=strip(D,ordinary)
    anon_budget=R.B//(X*(D//A)*E)  # Divide before rounding, never floor B/(X D) first.
    hi=raw/max([1,nlin,*[ordinary[r]/z for r,z in special.items()]])
    old=Fraction(1); branches=[Fraction(1)]*3; peak=[None]*3
    for j,v in product(range(g+1),range(k+1)):
        M=p**j*t**v;q0=max(3,2*M-1);solo=Fraction(M*M,q0)
        if any(q0*((-Z)%M or M)<=Z for Z in old_blocks):old=max(old,solo)
        if q0<=ext:
            joint=Fraction(3*M*M*(Y//M),2*q0*q0)
            old=max(old,min(solo,est*joint))
        cand=[Fraction(1)]*3
        # Named Euler is covered by hi (including exponent one). If q is not
        # named but divides a fixed sigma, it survives the exact stripping.
        if any(q0*((-Z)%M or M)<=Z for Z in fixed_sigs):cand[0]=solo
        if q0<=ext//E:
            # Anonymous emitter: exterior q does not divide D. The entire
            # anonymous ordinary pool costs at most ext*A/E after reserving
            # named inputs. Thus so does its emitter W, times q.
            # H divides the leftover target mass and is bounded from q*H<3W/2.
            limit=(3*anon_budget-1)//(2*q0*q0)
            if limit:
                Hmax=1
                for a in range(g-j+1):
                    Pa=p**a
                    if Pa>limit:break
                    b=0
                    while b<k-v and Pa*t**(b+1)<=limit:b+=1
                    Hmax=max(Hmax,Pa*t**b)
                cand[1]=min(solo,Fraction(3*M*M*Hmax,2*q0*q0))
        # Named emitter: refund the actual booked row, not a global maximum.
        for r, data in ors.items():
            other=E//named_extra[r]
            for (a,b),extra,C,z in data:
                if a+j>g or b+v>k or q0*extra*other>ext:continue
                # q divides C and q=-1 (mod M). Positive cofactor test.
                if q0*((-C)%M or M)>C:continue
                cand[2]=max(cand[2],min(solo,solo*ordinary[r]/z))
        old_i=solo if any(q0*((-Z)%M or M)<=Z for Z in old_blocks) else 1
        old_o=min(solo,est*joint) if q0<=ext else 1
        for i,c in enumerate(cand):
            c=min(c,old_i if i==0 else old_o)
            if c>branches[i]:branches[i]=c;peak[i]=[j,v]
    a=min(hi,raw/old);b=min(hi,raw/max(branches))
    assert b>=a
    return a,b,hi,[floor(raw/z) for z in branches],peak

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    domain=residual(); cells=[tuple(map(int,p.split(':'))) for p in sys.argv[1:]] or [(f,h) for f,h in domain if h%2==0]
    for f,h in cells:
        assert (f,h) in domain and not h%2
        a={19:30,R.T:f,R.SECOND[f]:h}; v=price(a,tuple(hints(state(a)[2])))
        print(json.dumps(dict(cell=[f,h],old=floor(v[0]),new=floor(v[1]),high=floor(v[2]),positions=v[3],peaks=v[4],closed=v[1]>R.B)),flush=True)
