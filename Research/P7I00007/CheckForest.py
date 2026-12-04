"""Stand-alone h=58 verification; run with python -I -S -B. No project imports."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
import json
from math import gcd, isqrt, log10, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = HERE.parent
B = 10**2400
P, rem = divmod(sum(7**j for j in range(19)), 419)
SAT = 1657512883366138664291
X = 7**18 * P**58
F = sum(P**j for j in range(59))
A, rem2 = divmod(F, SAT)
D = 419*F


def packet(path):
    def unique(pairs):
        out = dict(pairs)
        assert len(out) == len(pairs)
        return out
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def mr64(n):
    assert type(n) is int and 2 <= n < 2**64
    if n % 2 == 0:
        return n == 2
    t = n-1
    while not t % 2:
        t //= 2
    for base in (2,325,9375,28178,450775,9780504,1795265022):
        if base % n == 0:
            continue
        x, d = pow(base,t,n), t
        if x == 1:
            continue
        while x != n-1:
            d *= 2
            if d == n-1:
                return False
            x = x*x % n
    return True


def elliptic(n, row):
    nn,tr,k,a = map(int,row[:4]); p = tuple(map(int,row[4]))
    assert nn == n and gcd(n,6)==1 and k > 0 and tr**2 < 4*n
    pivot,r = divmod(n+1-tr,k)
    # Rounded-up fourth root is safe even for perfect fourth powers.
    assert not r and (isqrt(isqrt(n))+2)**2 < pivot < n
    x,y = p
    b = (y*y-x**3-a*x) % n
    assert gcd(4*a**3+27*b*b,n) == 1
    def add(h,j):
        if h is None: return j
        if j is None: return h
        x,y=h; v,w=j
        if (x-v)%n:
            top,bot=w-y,v-x
        elif (y+w)%n==0:
            return None
        else:
            assert (y-w)%n==0
            top,bot=3*x*x+a,2*y
        s=top*pow(bot,-1,n)%n   # every inversion works over every prime factor
        z=(s*s-x-v)%n
        return z,(s*(x-z)-y)%n
    def times(m,h):
        j=None
        while m:
            if m%2: j=add(j,h)
            m//=2
            if m: h=add(h,h)
        return j
    point=times(k,p)
    assert point is not None and times(pivot,point) is None
    return pivot


def certifier(g):
    old=packet(R/'FlashOvernight2400/Keys7low/718/certs/Closed718_h8.json')['ecpp']
    new=packet(R/'Dec04Frontier2400/LowKeys/Registry.json')['ecpp']
    counts=Counter()
    @cache
    def check(n):
        assert type(n) is int and n>=2
        if n < 2**64:
            assert mr64(n)
            counts['MR64']+=1
        elif str(n) in old or str(n) in new:
            v=n
            for row in new.get(str(n),old.get(str(n))):
                v=elliptic(v,row)
            assert v < 2**64
            check(v); counts['ECPP']+=1
        else:
            K=1; qs=set()
            for q,e,w in g['pock'][str(n)]:
                assert type(e) is int and e>=1 and 1<q<n and q not in qs
                check(q); qs.add(q); K*=q**e
                assert pow(w,n-1,n)==1 and gcd(n,pow(w,(n-1)//q,n)-1)==1
            assert (n-1)%K==0 and K*K>n
            counts['Pocklington']+=1
    return check,counts


def order_costs():
    fac=(2,13,19,15913,576791)
    assert prod(fac)==P-1 and all(mr64(z) for z in fac) and mr64(P)
    assert all(pow(2,(P-1)//z,P)!=1 for z in fac) and 3**5030<=B<3**5031
    orders=[o for o in range(3,5032,2) if (P-1)%o==0]
    assert orders==[13,19,247]
    def possible(n):
        return n>=3 and n%2 and all(n==b or pow(b,n-1,n)==1 for b in (2,3,5,7,11))
    losses={}
    for o in orders:
        # For b^e < P^(12v), b < P^ceil(12v/(o-1)). At this depth
        # equality of residues is equality of bases. v is capped at 57.
        maxdepth=(12*57+o-2)//(o-1)
        omega=pow(2,(P-1)//o,P)
        for j in range(1,o):
            if gcd(j,o)!=1: continue
            a=pow(omega,j,P); m=P
            for depth in range(1,maxdepth+1):
                assert 0<a<m and pow(a,o,m)==1
                if a%2 and a not in (1,7,19,P):
                    # Test actual capped valuation even if deeper than maxdepth.
                    val=depth
                    while val<57 and pow(a,o,P**(val+1))==1: val+=1
                    if a**(o-1)<P**(12*val):
                        s=isqrt(a)
                        if possible(a) or (s*s==a and s%4==1 and possible(s)):
                            losses[a]=(val,o-1)
                if depth<maxdepth:
                    # One Newton digit in the finite field (division by m exact).
                    h=(pow(a,o,m*P)-1)//m
                    a+=m*((-h*pow(o*a**(o-1),-1,P))%P); m*=P
    def overhead(demand):
        return prod((max(Fraction(1),Fraction(P**(12*min(v,demand)),z**e))
                     for z,(v,e) in losses.items()),start=Fraction(1))
    print('possible loss bases (v capped, min exponent):',losses)
    assert overhead(6)==1
    return overhead


def forest(g,check):
    roots=(419,SAT); child=defaultdict(list); bases=set(roots)
    for c,parent in g['edges']:
        assert type(c) is type(parent) is int and c not in bases
        bases.add(c); child[parent].append(c)
    order=list(roots)
    for z in order:
        check(z)
        assert z not in (2,7,P,19) and z < 2*P**51-1 and A%z and pow(z,247,P)!=1
        order.extend(child.get(z,()))
    assert len(order)==len(bases) and set(order)==bases
    # For a prime c != z, c | sigma(z^e) iff (e+1) is a multiple of
    # c (if z=1 mod c), otherwise a multiple of ord_c(z). Tabulate
    # the FIRST such odd index directly, without factoring c-1. Only
    # indices up to the raw B-cap matter. Include 19 as a veto.
    price={}; exponents=0
    for z in reversed(order):
        vals=[]; power=z*z
        while power<=B:
            vals.append(power); power*=z*z
        exponents+=len(vals)
        for c in [19,*child.get(z,())]:
            s=1; step=z*z%c; extra=(1+z)%c
            # sigma(z^(e+2)) = z² sigma(z^e) + z+1.
            for idx in range(len(vals)):
                s=(s*step+extra)%c
                if s==0:
                    d=2*idx+3
                    for at in range(idx,len(vals),d):
                        if c==19: vals[at]=0
                        else: vals[at]*=price[c]
                    break
        price[z]=min((x for x in vals if x),default=B+1)
    print('vertices',len(order),'even exponents',exponents,'root price logs',*[log10(price[z]) for z in roots]);return prod(price[z] for z in roots)


def main():
    if not __debug__: raise RuntimeError('assertions must be enabled')
    ledger=packet(R.parent/'StudyDec02/Key11x6/OpenFrontier.json')
    assert ledger['KeyToShards']['7,18']==['P7_I00007'] and ledger['ShardRemainders']['P7_I00007']==[[7,18]]
    assert not rem and not rem2 and gcd(D,X)==1 and gcd(419,F)==1 and A%SAT
    assert P%4==3 and mr64(7) and mr64(19)
    costs=order_costs()
    # v_P(sigma(q^alpha)) includes the q+1 part i and the q² atom.
    # Thus 0 <= i <= 57. All square-base losses permitted above.
    ii=[]
    for i in range(58):
        q=max(5,2*P**i-1); want=57-i
        if X*q*P**(12*want)<=B*costs(want): ii.append(i)
    assert ii==list(range(51,58))
    gfile=HERE/'Forest/Grown.json'; g=packet(gfile)
    print('Grown SHA256',sha256(gfile.read_bytes()).hexdigest())
    check,counts=certifier(g); M=forest(g,check); print('prime checks',dict(counts))
    joint=[]; geometric=[]
    for i in ii:
        Q=2*P**i-1; c=57-i
        assert X*D*Q**5>B # all non-linear Euler exponents
        # q | sigma(r^g) implies overlap H=gcd(D,r^g)>2XDQ²/(3B).
        # If v_r(D)<=1, then H<=r and unpaid r^g/H>=r; contradiction.
        assert 2*X*D*Q**2>3*B
        assert (X*D*Q)*(2*X*D*Q**2)>3*B**2
        for u in range(c+1):
            n=2*X*M*Q**2*P**(u+12*(c-u)); den=3*B
            assert n>den
            joint.append((Fraction(n,den),i,u))
        n=X*M*Q**2*P**c; den=2*B
        assert n>den; geometric.append((Fraction(n,den),i))
    def show(rows):
        v,*idx=min(rows); print(len(rows),'closed; weakest',idx,'ratio',float(v),'threshold log',log10(M)-log10(v.numerator)+log10(v.denominator))
    print('pure mass log',log10(M)); show(joint); show(geometric)
    print('VERIFIED: exact 7^18, P^58, 19 absent, N <= 10^2400')

if __name__=='__main__': main()
