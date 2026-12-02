"""Exact complete coverage of the pure-output high linear Euler relaxation."""
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import gcd,prod
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Tail import B,D,X,P,S,W,phi,windows,prime64,net
Q=10**26
BAN=7*11*19
F=X**40*D**5*(P**268*S**101)**78*10**1200
H=B**40*2**594


def mr_witness(n,a):
    d=n-1;s=0
    while d%2==0:d//=2;s+=1
    x=pow(a,d,n)
    if x in (1,n-1):return False
    for _ in range(s-1):
        x=x*x%n
        if x==n-1:return False
    return True


def ints(row,n):
    assert type(row) is list and len(row)==n and all(type(x) is int and x>0 for x in row)


def unique(pairs):
    out=dict(pairs)
    assert len(out)==len(pairs)
    return out


@cache
def satellite_net(t,e):
    # Small owners can have a deficient price; allow the full rational refund.
    from VerifyJoint import sigma_valuation
    best=None
    assert 3**5099>B
    for k in range(max(2,2*((e+1)//2)),5099,2):
        power=t**k
        if power>B:break
        sigma=(power*t-1)//(t-1)
        if gcd(sigma,BAN)>1:continue
        m=P**sigma_valuation(P,t,k)*S**sigma_valuation(S,t,k)
        cost=Fraction(power**20,m**39)
        best=cost if best is None else min(cost,best)
    assert best is not None and best>0
    return best


def pure_rows(lower,upper):
    for h,d,lo,hi in windows(lower):
        if d!=h+1 or not prime64(d):continue
        for r in range(lo|1,hi+1,2):
            if r in (P,S) or gcd(r,BAN)>1 or not prime64(r):continue
            q=phi(d,r)
            if q<lower or (upper is not None and q>=upper) or q*r**h>W or q%4!=1 or gcd(q*(q+1),BAN*P*S)>1 or gcd(q,D*X)>1:continue
            yield 1,r,h,q


def run(data, lower=Q, upper=None, expected=(255,5), mixed=False, high_height=False, height_four=False, euler31=False):
    assert data.keys()=={'rows','cert','residual'}
    for row in data['rows']:
        ints(row[:3],3)
        assert type(row) is list and len(row)==4 and type(row[3]) is int and row[3]>=0
    for row in data['residual']:
        ints(row[:3],3)
        assert type(row) is list and len(row)==4 and type(row[3]) is list
        for atom in row[3]:ints(atom,2)
    for k,v in data['cert'].items():
        assert str(int(k))==k and int(k)>=2**64 and type(v) is list and v
        for item in v:ints(item,3)
    @cache
    def prime(n):
        if n<2**64:return prime64(n)
        cert=data['cert'][str(n)]; fac=prod(t**e for t,e,a in cert)
        assert len({t for t,e,a in cert})==len(cert)
        assert (n-1)%fac==0 and fac*fac>n
        assert all(e>0 and t<n and prime(t) and pow(a,n-1,n)==1
                   and gcd(pow(a,(n-1)//t,n)-1,n)==1 for t,e,a in cert)
        return True
    records=unique([((r,h,q),t) for r,h,q,t in data['rows']])
    if euler31:
        from Euler31 import L as euler31_lower
        assert not (mixed or high_height or height_four) and (lower,upper)==(euler31_lower,None)
    elif height_four:
        assert not mixed and not high_height and (lower,upper) in ((18*10**24,2*10**25),(16*10**24,18*10**24),(14*10**24,16*10**24),(12*10**24,14*10**24),(10**25,12*10**24))
    elif high_height:
        assert not mixed and (lower,upper)==(10**23,2*10**25)
    elif mixed or 2*lower**2<=W:
        from Cofactor import caps
        composite,_,nonpure=caps()
        assert lower>=10**24 and lower>max(z for _,_,z in composite)
        if mixed:
            assert (lower,upper) in ((4*10**25,nonpure+1),(3*10**25,4*10**25),(2*10**25,3*10**25))
        else:
            assert lower>nonpure
    small=unique([((r,h,q),v) for r,h,q,v in data['residual']])
    full=set(); trial=0; decided=0; checked_small=set()
    if euler31:
        from Euler31 import direct_rows
        source=direct_rows(lower)
    elif height_four:
        if lower==10**25:
            from Band10 import direct_rows
        elif lower==12*10**24:
            from Band12 import direct_rows
        elif lower==14*10**24:
            from Band14 import direct_rows
        elif lower==16*10**24:
            from Band16 import direct_rows
        else:
            from Band18 import direct_rows
        source=direct_rows(lower,upper)
    elif high_height:
        from StripBand import band_rows
        source=band_rows(lower,upper,min_height=6)
    elif mixed:
        if lower==2*10**25:
            from StripBand import band20_rows as band_rows
        elif lower==3*10**25:
            from Band30Count import band_rows
        else:
            from Band40Count import band_rows
        source=band_rows(lower,upper)
    else:
        source=pure_rows(lower,upper)
    counts={}
    for cofactor,r,h,q in source:
        a=counts.setdefault(h if high_height else cofactor,[0,0,0]);a[0]+=1
        trial+=1
        if any(mr_witness(q,z) for z in range(2,38)):
            decided+=1
            continue
        a[1]+=1
        key=(r,h,q);t=records[key];full.add(key)
        z=(q+1)//(62 if euler31 else 2)
        left=F*(q*r**h)**40
        right=H*31**78 if euler31 else H
        if t==0:
            a[2]+=1
            atoms=small[key]; checked_small.add(key)
            assert len({u for u,e in atoms})==len(atoms)
            assert all(prime(u) and u<=10**8 and u not in (r,q) and gcd(u,D*X*BAN)==1 and e>0 for u,e in atoms)
            assert prod(u**e for u,e in atoms)==z
            # These children are small: drop the entire leave-one-out premium,
            # rather than counting their costs as a second price. Do not buy
            # the cofactor's separate 5, even if present, as another owner.
            c=prod((satellite_net(u,e) for u,e in atoms),start=Fraction(1))
            assert left*c.numerator**2>right*c.denominator**2*10**1200
            continue
        assert t>10**8 and t not in (q,r) and gcd(t,D*X*BAN)==1 and prime(t)
        assert z%t==0
        c,ah=net(t)
        assert left*c.numerator**2>right*c.denominator**2
    if high_height:assert counts=={6:[283,140,6],10:[3,1,0],36:[1,0,0]}
    if mixed:
        summary={2:{1:[5472,584],5:[1914,229],29:[1,0]},
                 3:{1:[5604,474],5:[1549,169]},4:{1:[4691,389],5:[1229,126]}}[lower//10**25]
        assert {c:a[:2] for c,a in counts.items()}==summary
        if lower==4*10**25:assert counts=={1:[4691,389,8],5:[1229,126,4]}
    assert full==records.keys()
    assert checked_small==small.keys() and (len(full),len(checked_small))==expected
    return dict(relaxed_cases=len(full),compositeness_witnesses=decided,trial=trial,
                large_satellite_exclusions=len(full)-len(checked_small),small_satellite_exclusions=len(checked_small),unresolved=[])

if __name__=='__main__':
    assert __debug__
    raw=(HERE/'PureSatellites.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()=='ea6f62703517739249677673062ad3562ed4d4e377d2333a1e3e374c3eb8c8a4'
    d=json.loads(raw,object_pairs_hook=unique)
    print(json.dumps(run(d),sort_keys=True),flush=True)
