"""Additional exact windows, conditional on the C certificate's exterior linear Euler premise."""
from fractions import Fraction
from itertools import product
from math import gcd,isqrt,prod
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Linear import ratio_data,losses,strip
from Survey import R,O,state

# First three: C's published input. Fourth: additional 64-bit exact factor.
S=R.SECOND[18]; T=R.T; FIX={19:30,T:18,S:48}
POOL=(2890091,34695907,1349274194381)
EXTRA=(1874905028963,)

def udiv(n,d=1):return int(Fraction(n,d))

def solve(hints):
    assert set(hints)==set(hints)&set(POOL+EXTRA)
    assert all(O.owner_registry()(p) and state(FIX)[2]%p==0 for p in hints)
    X,D,ext,g,k,ordinary,special,opts=ratio_data(FIX,hints)
    A=strip(D,ordinary);Y=T**g*S**k;B=R.B
    E={r:min(a[1] for a in ls) for r,ls in opts.items()}; E0=prod(E.values())
    cap=ext//E0
    outside=B//(X*(D//A)*E0)
    L=losses(T,S,g,k,B//X,tuple(set(FIX)|set(ordinary)),False)[0]
    raw=Fraction(X*Y**2*prod(ordinary.values()),L)
    top=max([1,*ordinary.values()]); old={}; new={}; reason={}
    for j,v in product(range(g+1),range(k+1)):
        M=T**j*S**v;lo=max(3,2*M-1)
        solo=min(cap,udiv(B*M*M,raw));
        old_hi=min(solo,isqrt(udiv(3*B*M*Y*top,2*raw)))
        a=max(1,(lo+1+2*M-1)//(2*M));a+=a%2==0
        while gcd(a,T*S)>1:a+=2
        def window(h):
            b=(h+1)//(2*M);b-=b%2==0
            while a<=b and gcd(b,T*S)>1:b-=2
            return (a,b) if a<=b else None
        if (w:=window(old_hi)) is None:continue
        old[j,v]=w
        # For the anonymous emitter W=r^e with target supply H, qH<3W/2
        # and qW<=outside. Separately N>raw*2q²/(3M²H).
        # Maximize the allowed q over all exact divisors H of Y/M.
        anon=0
        for i in range(g-j+1):
            ti=T**i
            for u in range(k-v+1):
                H=ti*S**u
                U=isqrt(min((3*outside-1)//(2*H),udiv(3*B*M*M*H,2*raw)))
                anon=max(anon,min(solo,U))
        named=0
        for r,rows in opts.items():
            other=E0//E[r]
            for (i,u),extra,C,z in rows:
                if i+j>g or u+v>k:continue
                Q=min(solo,ext//(other*extra),udiv(B*M*M*ordinary[r],raw*z))
                cof=(-C)%M or M
                Q=min(Q,C//cof)
                named=max(named,Q)
        nh=min(old_hi,max(anon,named));reason[j,v]=(anon,named)
        if (nw:=window(nh)) is not None:new[j,v]=nw
    return old,new,reason

def summary(old,new):
    endpoints=[(2*T**j*S**v*a-1,2*T**j*S**v*b-1) for (j,v),(a,b) in new.items()]
    return dict(old_pairs=len(old),remaining=len(new),excluded=[list(z) for z in old.keys()-new.keys()],
                strict_shrinks=sum(new[z]!=old[z] for z in new),
                qlo=str(min(a for a,b in endpoints)),qhi=str(max(b for a,b in endpoints)))

if __name__=='__main__':
    assert __debug__
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--extra',action='store_true');p.add_argument('--windows',action='store_true');p.add_argument('--check',action='store_true');args=p.parse_args()
    old,new,reason=solve(POOL+(EXTRA if args.extra else ()))
    z=summary(old,new);z['excluded'].sort()
    key='ExtraOwner' if args.extra else 'Matched'
    z['windows']=[[j,v,str(a),str(b)] for (j,v),(a,b) in new.items()]
    assert (len(old),len(new),z['strict_shrinks'])==((156,150,100) if args.extra else (204,204,123))
    if args.check:
        assert z==json.loads(Path(__file__).with_name(f'Exterior48{key}.json').read_bytes())
        if args.extra:
            matched=json.loads(Path(__file__).with_name('Exterior48Matched.json').read_bytes())
            m={(j,v):(int(a),int(b)) for j,v,a,b in matched['windows']}
            assert len(m.keys()-new.keys())==54 and all(m[k][0]<=a<=b<=m[k][1] for k,(a,b) in new.items())
            assert 10**373<int(z['qlo'])<=int(z['qhi'])<10**494
    if not args.windows:z.pop('windows')
    print(json.dumps(z,sort_keys=True))
