"""Joint small ordinary net premium; larger certified owners charged only when Euler-incompatible."""
import argparse
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as F
from functools import cache
from math import gcd,prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent; RESEARCH=HERE.parents[2]
sys.path.insert(0,str(RESEARCH/'Conserved2400'/'D'))
import Premium as H
Z=H.Z
sys.path.insert(0,str(RESEARCH/'ExactPricing2400'/'LinearPilot'))
from OwnerProfile145 import baseline, EXTRA
from SatellitePrimes import certified as baseline_prime, pocklington

@cache
def certified(n):
    if n==1173922372300235340427:
        return pocklington(n,((2,1,2),(3,1,2),(7,1,2),(23,2,2),(52836545697193057,1,2)))
    if n<2**64:return baseline_prime(n)
    sys.path.insert(0,str(HERE))
    from PrimeProof import tree
    return tree(n,baseline_prime)
from SmallBudget import factors, sig, D
from FastOriginNet import net
from VerifyOrigin61 import forbidden_lengths
P,S=31,3229

def need(ok,s):
    if not ok:raise ValueError(s)

def hints(frozen=False):
    from contextlib import redirect_stdout
    from io import StringIO
    with redirect_stdout(StringIO()): rows,_=baseline(10**537)
    out={k:set(v) for k,v in rows.items()}
    for k,v in EXTRA.items():out.setdefault(k,set()).update(v)
    out.setdefault((3500201,4),set()).add(689261)
    for key,v in { (3,22):1001523179, (419,4):996625831, (73,6):153436090543, (563,4):100648118041 }.items():
        out.setdefault(key,set()).add(v)
    out.setdefault((28792661,4),set()).update((502421,2154683759191,4095851581))
    out.setdefault((11261,4),set()).update((205201,505632791))
    for key,ss in { (29,22):(131327761273,1173922372300235340427), (1093,8):(398581,10010548486153), (13,18):(12865927,9468940004449), (79,12):(8346157,551604349222681), (8713,4):(2208061,84206951), (47,18):(65247271367,46808539630950829), (13,12):(264031,1803647), (53,12):(3297113,11681692691969), (991,6):(85581973,11078936989), (997,6):(176281309,5576998183) }.items():
        out.setdefault(key,set()).update(ss)
    import json
    overlay=HERE/('NetHints120.json' if frozen else 'NetHints.json')
    if frozen:
        from hashlib import sha256
        need(sha256(overlay.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='18a2a0ddb68aa2746ffc82145e581739aacaab3f88b1d3fa95f8d231857a1a1a','stage120 hint pin')
    else:
        f=HERE/'PrimeSources.json'
        if f.exists():
            for r,a,ps in json.loads(f.read_bytes()):out.setdefault((r,a),set()).update(ps)
    if overlay.exists():
        for r,a,ps in json.loads(overlay.read_bytes()):out.setdefault((r,a),set()).update(ps)
    return out

def valuation(n,p):
    e=0
    while not n%p:n//=p;e+=1
    return e

@cache
def forbidden(r):return tuple(forbidden_lengths(r))

@cache
def large_cost(r,minimum):
    # Compare rational net_20 to an integer twentieth power, never round up.
    from ExactRoot import root
    v,_=net(r,minimum)
    n=root(v.numerator//v.denominator,20)
    need(n**20*v.denominator<=v.numerator<(n+1)**20*v.denominator,'bad lower net root')
    return max(1,n)


@cache
def cached_bank():return H.bank()

def run(K,qmin=10**8+1,scan=300000,trial=150000,near=False,euler_flow=(0,0),initial=None,actual_q=None,rawcap=None,prior=None,internal=False,omit_emitter=False,omit_large=False,exterior=False,satellite_flow=False,dynamic_tail=False,stratify=False):
    sys.path.insert(0,str(HERE.parents[1]/'HighBlocks'))
    need(__debug__ and 10**8<qmin and 3<=scan<Z.T,'scope')
    def eligible(r):return near and r%4==1 and gcd((r+1)//2,7*11*19)==1 and tuple(valuation(r+1,t) for t in (P,S))==euler_flow
    need(not internal or not near and actual_q is None,'internal far only')
    need(not exterior or not near and not internal,'separate exterior Euler scope')
    need(not omit_large or not (near or internal or omit_emitter),'large-emitter scope')
    need(not omit_emitter or not near and not internal and actual_q is None,'omitted small supplier scope')
    cap=10**K if rawcap is None else rawcap
    need(isinstance(cap,int) and cap>0,'bad cap')
    exc=cached_bank();need(len(exc)==1203 and sum(map(len,exc.values()))==1204,'bank')
    extra=hints(frozen=K<=120)
    # Large targets may be Euler. No modular assumed Euler return for this packet.
    # If a previous uniform far price was already proved, a *named* exterior
    # candidate t must itself pass that price at its exact heights, or it cannot
    # be Euler. No feedback from the new K into its own classification.
    if prior is not None:
        need(not near and prior<K,'circular predecessor')
        from VerifyOrigin61 import X as X0,Y as Y0,B as B0
        prev_left=X0**40*D**5*Y0**78*10**(40*prior);prev_right=B0**40*2**594
    @cache
    def ordinary(t):
        # Named large satellites are outside D by construction; if the Euler
        # location is internal, not a single such owner can be the Euler.
        if internal or near or actual_q is not None and t!=actual_q or t<qmin or t%4!=1 or gcd(t+1,7*11*19)>1:return True
        if prior is None:return False
        mm=P**valuation(t+1,P)*S**valuation(t+1,S)
        return prev_left*t**40>=prev_right*mm**78
    @cache
    def satellite_children(t,minimum):
        # ORDINARY named t^h: if h does not equal its first feasible even
        # exponent, residues can change, so only children shared by *every*
        # individually affordable exponent may be demanded. Unaffordable
        # lengths already violate this one row's threshold 10^K. No bank
        # rebates or additional satellite net are being charged for its output.
        # In this opt-in variant the theorem bounds the ACTUAL satellite
        # weight, not the product of height-minimized weights by itself.
        out=None;h=minimum;raw=10**2400
        while t**h<=raw:
            if not any((h+1)%d==0 for d in forbidden(t)):
                z=sig(t,h);g=P**valuation(z,P)*S**valuation(z,S)
                if (t**h)**20<=((cap+1)**20)*g**39:
                    ds={u:v for u,v in dict(factors(t,h,trial,Z.T)).items() if u<=Z.T and u!=t}
                    out=ds if out is None else {u:min(v,ds[u]) for u,v in out.items() if u in ds}
                    if not out:break
            h+=2
        return {} if out is None else out
    @cache
    def price(r,a):
        c=H.cost(r,a)
        if K<=120:return c  # immutable accepted baseline
        z=sig(r,a);g=P**valuation(z,P)*S**valuation(z,S)
        if g==1:return c
        # Withdraw a row from the arbitrary-subset bank only when it can pay
        # a positive net. Its input over g^(39/20) is r^a/g² times g^(1/20).
        # Round the last factor DOWN with a checked binary rational denominator.
        from ExactRoot import root
        scale=256;lo=root(g*scale**20,20)
        need(lo**20<=g*scale**20<(lo+1)**20,'bad raw rounding')
        return max(c,F(r**a*lo,g*g*scale))
    @cache
    def children(r,a):
        z=sig(r,a);f=F(z,r**a);ds=dict(factors(r,a,trial,Z.T))
        # Independently test a stripped residual below the deterministic 64-bit
        # primality range. No claim that the remaining composite is squarefree.
        residual=z//prod(t**v for t,v in ds.items())
        named=set(extra.get((r,a),()))
        if Z.T<residual<2**64 and certified(residual):named.add(residual)
        for t in named:
            need(certified(t) and sig(r,a)%t==0,'bad named child')
            if t<=Z.T or (D%t and t not in (P,S) and t not in REBATES):ds[t]=valuation(sig(r,a),t)
        return ds,f
    # No separately priced satellite can collide with either historical rebate.
    sys.path.insert(0,str(HERE))
    from Rebates import FAMILY as REBATES
    pri=tuple(r for r in range(3,scan+1,2) if Z.sieve[r] and r not in Z.fixed|Z.forbid)
    if stratify:
        need(exterior and not (near or omit_large or omit_emitter),'stratified scope')
        # At h=2, g=1 whenever BOTH target cubics are nonzero. Such a
        # regular base costs r²; at h>=4 nonexceptional cost >=r^(h/2)
        # also gives >=r². Only exceptional bases or Φ3-return classes can
        # use a cheaper future slot. Enumerate all such nonexceptional prime
        # bases <=scan exactly, and overestimate their tail above scan.
        from heapq import merge
        from itertools import islice
        cube_roots=[(t,u) for t in (P,S) for u in range(t) if (u*u+u+1)%t==0]
        extra_cubic=sorted(set(islice(merge(*(range(scan+1+(u-scan-1)%t,scan+100000+1,t) for t,u in cube_roots)),2000)))
        cheap_cubic=tuple(t for t in pri if t not in exc and ((t*t+t+1)%P==0 or (t*t+t+1)%S==0))+tuple(extra_cubic)
    pi=sorted(exc);tails=[F(1)]*(len(pi)+1)
    for n in reversed(range(len(pi))):tails[n]=tails[n+1]*F(pi[n],pi[n]-1)
    @cache
    def small_lower(r,minimum):
        # Nonexceptions pay >=r^(h/2); any exceptions below that were explicitly listed.
        if K>120:
            # Nonexceptional h>=2*minimum pays at least r^minimum. Enumerate
            # the finite smaller exponents and every true exception above it.
            vals=[r**minimum]+[price(r,h) for h in range(minimum,2*minimum,2) if not any((h+1)%d==0 for d in forbidden(r))]
            return min(vals+[price(r,h) for h in exc.get(r,{}) if h>=2*minimum])
        return min([r**(minimum//2)]+[v for h,v in exc.get(r,{}).items() if h>=minimum])
    @cache
    def factors_euler(z,lim):
        from SmallBudget import small_divisors, sieve
        return small_divisors(z,sieve(lim),Z.T)
    @cache
    def distinct_upper(pos,k):
        # Distinct nonexceptional future small bases are primes in pri. Beyond
        # its finite end relax to consecutive integers starting at scan+1.
        xs=list(pri[pos:pos+k]);xs.extend(range(scan+1,scan+1+k-len(xs)))
        return F(prod(xs),prod(x-1 for x in xs))
    @cache
    def two_tier_envelope(pos,ind,k):
        cc=cheap_cubic[pos:pos+k];need(len(cc)==k,'insufficient cubic envelope')
        pc=F(1);upper=pc
        for j in range(k+1):
            upper=max(upper,pc*distinct_upper(ind,(k-j)//2))
            if j<k:pc*=F(cc[j],cc[j]-1)
        return upper
    @cache
    def cheap(first):
        return tuple(sorted(min(exc[t].values()) for t in pi[first:]))
    # D is rough and, except possibly a single internal Euler, every
    # large component outside D is ordinary and costs at least (T+1)^2.
    # Count all D-owners with their roughness, other large slots by size;
    # in far mode allow an extra Euler abundance factor (even if internal).
    from VerifyJoint import X,A,C,R,B
    if exterior:R=5*10**12  # certified both-block roughness, not a global prime floor
    n=0
    while R**(n+1)<=D:n+=1
    k=0
    while (Z.T+1)**(2*(k+1))<=B//(X*D*(qmin if exterior else 1)):k+=1
    tail=F(R,R-n)*F(Z.T,Z.T-k)*(1 if near or internal else F(qmin,qmin-1))
    need(tail<=Z.tail,'weaker than historical abundance tail')
    stats=Counter()
    @cache
    def source_lower(r):
        h=2
        while sig(r,h)<qmin:h+=2
        return F(r**(h+1)-1,r**(h+1))
    def dfs(known,demand,bill,ab,lower,euler=0,free=0):
        stats['nodes']+=1
        if satellite_flow:
            need(exterior and not (omit_emitter or omit_large),'recursive satellite scope')
            inherited={}
            for t,v in demand.items():
                if t<=Z.T or not (v>1 or ordinary(t)):continue
                for u,w in satellite_children(t,v+v%2).items():inherited[u]=inherited.get(u,0)+w
            if inherited:
                demand=demand.copy()
                for u,w in inherited.items():demand[u]=max(w,demand.get(u,0)) # never add the same satellite output twice
        if (ab if not free else ab*source_lower(free))>=2 or any(t in Z.forbid for t in demand) or any(demand[t]>a for t,a in known.items() if t in demand and t!=free) or any(demand.get(t,0)>v for t,v in Z.caps.items()):return
        pending={t:(a+a%2) for t,a in demand.items() if t not in Z.fixed and t not in known}
        if any(t<lower for t in pending):return
        sat={t:a for t,a in pending.items() if t>Z.T}
        small={t:a for t,a in pending.items() if t<=Z.T}
        # Only charge definite ordinary large owners, once per support base. Lower
        # bound may be omitted even when it is >1. No upper-abundancy double charge:
        # all satellites stay in the universal >T abundance envelope.
        mult=prod(large_cost(t,a) for t,a in sat.items())
        # At most ONE large satellite may be the actual Euler! If multiplicity
        # demanded already exceeds one, it must be ordinary even in far mode.
        # Delete the largest ambiguous net, a worst-case refund. The product
        # divided by this maximum is monotone in demands/new factors (all >=1).
        refund=max((large_cost(t,a) for t,a in sat.items() if demand[t]==1 and not ordinary(t)),default=1)
        if omit_large:
            # Delete at most two distinct owners (the Euler and the supplier).
            # Refund both biggest even if neither is eligible: this deliberately
            # weaker symmetric deletion stays monotone as new demands arrive.
            refund=prod(sorted((large_cost(t,a) for t,a in sat.items()),reverse=True)[:2])
        mult//=refund
        use=bill*mult
        branch_tail=tail
        if dynamic_tail:
            need(exterior and not near,'dynamic tail scope')
            # Pay bare known inputs for COUNTING ONLY; do not add them to
            # the net price. Actual named ordinary satellites are disjoint
            # from XD, q and all assigned small rows. For odd incoming v the
            # true ordinary height is even >=v+1. Ambiguous t stay in tail.
            paid={t:a for t,a in sat.items() if demand[t]>1 or ordinary(t)}
            bare=prod(r**h for r,h in known.items())*prod(t**a for t,a in paid.items())
            room=B//(X*D*qmin*bare)
            if not room:return
            nfree=0;unit=(Z.T+1)**2
            while room>=unit:room//=unit;nfree+=1
            nfree=min(nfree,k-len(paid))
            if nfree<0:return
            branch_tail=F(R,R-n)*F(qmin,qmin-1)*F(Z.T,Z.T-nfree)*F(prod(paid),prod(t-1 for t in paid))
        def mincharge(t,a):
            ordinary_cost=small_lower(t,a)
            return min(ordinary_cost,t) if not euler and demand[t]==1 and eligible(t) else ordinary_cost
        mandatory=[mincharge(t,a) for t,a in small.items()]
        if use*prod(mandatory)>cap*(max(mandatory,default=1) if omit_emitter and not free else 1):return
        if small:
            forced=True;r=max(small,key=lambda t:small_lower(t,small[t]));rs=(r,)
        else:
            if ab*branch_tail>=2: raise ArithmeticError(('open',K,known,lower,stats))
            forced=False
            def may(r):
                # Nonexceptional owners each consume >=r; exceptional subset is
                # allowed free and in the first relaxation may also be double-counted.
                w=use*r;k=0
                while w<=cap:k+=1;w*=r
                k+=int(omit_emitter and not free)
                first=bisect_left(pi,r)
                rhs=ab*branch_tail*(distinct_upper(bisect_left(pri,r),k) if K>120 else F(r,r-1)**k)
                if stratify and k:
                    # j inexpensive cubic slots also pay at least r each;
                    # each of the k-j leftover log-r units buys at most
                    # floor((k-j)/2) regular slots. The two prime lists may
                    # overlap only in this relaxing abundance envelope.
                    upper=two_tier_envelope(bisect_left(cheap_cubic,r),bisect_left(pri,r),k)
                    rhs=min(rhs,ab*branch_tail*upper)
                if rhs*tails[first]<2:return False
                # Only exceptions affordable on their cheapest actual exponent
                # can occur. Include them all free in the upper envelope. This
                # monotonically decreases with r; nonexceptional slots use >=r.
                # Use the smaller of two safe envelopes; a product of the
                # cheapest exception costs limits their count without assigning
                # multiple exponents to the same prime. Charge them no cost in
                # the ordinary slot bound (a relaxation).
                if r>=30000:
                    w=use;ek=0
                    for v in cheap(first):
                        if w*v>cap:break
                        w*=v;ek+=1
                    if rhs*F(r,r-1)**ek<2:return False
                return True
            if may(scan+1):raise ArithmeticError(('sieve sentinel',K,known,lower,dict(stats),str(use)))
            lo,hi=lower,scan+1
            while lo<hi:
                mid=(lo+hi)//2
                if may(mid):lo=mid+1
                else:hi=mid
            rs=pri[bisect_left(pri,lower):bisect_left(pri,lo)]
        for r in rs:
            if r in known:continue
            if omit_emitter and not free:
                dfs({**known,r:0},demand,bill,ab*F(r,r-1),lower if forced else r+1,euler,r)
            if not euler and eligible(r) and demand.get(r,0)<=1 and use*r<=cap:
                zz=(r+1)//2
                ds=dict(factors_euler(zz,trial));nn=demand.copy()
                for t,v in ds.items():nn[t]=nn.get(t,0)+v
                dfs({**known,r:1},nn,bill*r,ab*F(r+1,r),lower if forced else r+1,r)
            a=small.get(r,2);stop=max(exc.get(r,{}),default=0)
            while a<=stop or use*r**(a//2)<=cap:
                if not any((a+1)%d==0 for d in forbidden(r)):
                    c=price(r,a)
                    if use*c<=cap:
                        ds,f=children(r,a);nn=demand.copy()
                        for t,v in ds.items():nn[t]=nn.get(t,0)+v
                        dfs({**known,r:a},nn,bill*c,ab*f,lower if forced else r+1,euler,free)
                a+=2
    initial=initial or {}
    if initial or actual_q is not None:
        need(not near and actual_q is not None and actual_q>=qmin and actual_q%4==1,'fixed Euler scope')
        for t,v in initial.items():
            need(certified(t) and 2<t<=Z.T and v>=1 and ((actual_q+1)//2)%t**v==0,'unproved Euler output')
    dfs({}, initial, F(1), Z.I, 3)
    return dict(K=K,qmin=qmin,nodes=stats['nodes'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('K',type=int);p.add_argument('--minimum',type=int,default=10**8+1);p.add_argument('--scan',type=int,default=300000);p.add_argument('--trial',type=int,default=150000)
    p.add_argument('--near-origin',action='store_true');p.add_argument('--flow',type=int,nargs=2,default=(0,0))
    p.add_argument('--prior',type=int,help='previously proved uniform far net exponent');p.add_argument('--internal',action='store_true',help='conditional q|D: all named exterior satellites ordinary')
    p.add_argument('--omit-emitter',action='store_true',help='remove one small actual supplier input and all its outputs')
    p.add_argument('--omit-large',action='store_true',help='omit one large exterior supplier plus the Euler row from all satellite charges')
    p.add_argument('--exterior',action='store_true',help='consume separately proved Euler exteriority for the unpriced abundance tail')
    p.add_argument('--stratify',action='store_true',help='use r² base floor except in the true cubic return/exception classes')
    p.add_argument('--dynamic-tail',action='store_true',help='account named ordinary bases at their own abundance and deduct their bare size from the tail count')
    p.add_argument('--satellite-flow',action='store_true',help='enforce common children over every individually affordable ordinary satellite height')
    a=p.parse_args();print('PASS net',run(a.K,a.minimum,a.scan,a.trial,a.near_origin,tuple(a.flow),prior=a.prior,internal=a.internal,omit_emitter=a.omit_emitter,omit_large=a.omit_large,exterior=a.exterior,satellite_flow=a.satellite_flow,dynamic_tail=a.dynamic_tail,stratify=a.stratify))
