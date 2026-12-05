"""Apply the T/19/5 market to ten marginal exact no-three leaves."""
from fractions import Fraction
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroFiveAxis import census
from H1ZeroMarket import P,T,Q,B,sig_mod,small_data
from H1ZeroAdvance import manifest as parent

TARGETS=(400,396,380,382,372,364,366,358,354,352)
FROZEN=((400,2953),(396,2945),(380,2916),(382,2915),(372,2908),(364,2895),(366,2882),(358,2871),(354,2881),(352,2874))


def cover():
    old=parent()['remaining']; cut=sorted(e for e,_ in FROZEN)
    assert len(old)==182 and len(cut)==len(set(cut))==10 and set(cut)<=set(old)
    remaining=sorted(set(old)-set(cut)); assert len(remaining)==172
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=cut,remaining=remaining)


def price(es=TARGETS):
    assert __debug__
    M=parent(); assert es and len(es)<=20 and len(es)==len(set(es)) and set(es)<=set(M['remaining'])
    ps,rt=small_data(); outer=P.outer_capacity(); cert=P.O.owner_registry()
    # Each affordable power has h+1<=floor(log_3 outer)+1, so its 5 return
    # is at most floor(log_5 of that integer); larger 5 deficits need
    # multiple ordinary input bases, not further individual residue classes.
    from H1ZeroMarket import max_power
    cap5=max_power(max_power(outer,3)+1,5)
    bases,work=census(outer,17,29,cap5)
    assert bases is not None
    out=[]
    for e in es:
        fixed={**P.F,5:e}; X,Y,D=P.state(fixed)
        assert D%3 and Y%3
        gap={p:u-P.val(Y,p) for p,u in fixed.items()}
        assert min(gap.values())>=0 and gap[T]<=17 and gap[Q]<=29
        known=tuple(P.divisors(D,rt))+{10:(12207031,),12:(305175781,)}.get(e,())
        assert len(known)==len(set(known)) and all(cert(p) and p not in fixed and D%p==0 for p in known)
        parity={p:(lambda c:c+c%2)(P.val(D,p)) for p in known}
        ar={**fixed,**parity}
        x=prod(p**u for p,u in ar.items()); y=prod(P.R.C.sigma(p,u) for p,u in ar.items())
        rough=P.strip(D,known)
        blocks=P.components([P.strip(b,(2,*fixed,*known)) for p,u in fixed.items() for b in P.cyclo(p,u+1)])
        assert gcd(rough,rt[0])==1 and prod(blocks)==rough
        U=B//(x*rough*(P.CAP+1)**sum(isqrt(b)**2!=b for b in blocks))
        if y>2*x or not U:
            out.append(dict(v5=e,closed=True,reason='mandatory Abundance' if y>2*x else 'mandatory mass'))
            continue
        qs=tuple(gap); caps=tuple(gap.values()); ms=tuple(p**(gap[p]+1) for p in qs)
        at=tuple(qs.index(p) for p in (T,Q,5))
        weights=(T,Q,5)
        powers=tuple(tuple(p**(4*j) for j in range(gap[p]+1)) for p in weights)
        den=lambda v:prod(powers[i][v[k]] for i,k in enumerate(at))
        zero=(0,)*len(gap); dp={zero:1}
        for p in sorted(set(known)|(bases-fixed.keys()-{3})):
            h=parity.get(p,2); w=p**h; col={}
            lim=U*w if p in parity else (U if D%p else B//X)
            while w<=lim:
                if sig_mod(p,h,3):
                    z=tuple(sig_mod(p,h,m) for m in ms)
                    if all(z):
                        v=tuple(P.val(a,q) for a,q in zip(z,qs))
                        if p in parity or (w*w<den(v) and y*P.R.C.sigma(p,h)<=2*x*w):col.setdefault(v,w)
                w*=p*p; h+=2
            nxt={} if p in parity else dp.copy()
            for a,w in dp.items():
                for b,v in col.items():
                    s=tuple(i+j for i,j in zip(a,b))
                    if any(i>j for i,j in zip(s,caps)):continue
                    c=w*v
                    if s not in nxt or c<nxt[s]:nxt[s]=c
            dp=nxt
        if not dp:
            out.append(dict(v5=e,closed=True,reason='empty market'))
            continue
        value=X*X*den(caps)*min(Fraction(w*w,den(v)) for v,w in dp.items())
        out.append(dict(v5=e,closed=value>B*B,floor=(len(str(value.numerator//value.denominator))-1)//2,dp=len(dp)))
    return dict(scope=[18,1,0],prior=len(M['remaining']),work=work,rebate_bases=len(bases),rows=out)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('e',nargs='*',type=int)
    a.add_argument('--check',action='store_true')
    a.add_argument('--manifest',action='store_true')
    x=a.parse_args(); assert sum(map(bool,(x.e,x.check,x.manifest)))<=1
    z=cover() if x.manifest else price(tuple(x.e) or TARGETS)
    if x.check:
        assert z['work']==3757 and z['rebate_bases']==8
        assert tuple((r['v5'],r['floor']) for r in z['rows'])==FROZEN and all(r['closed'] for r in z['rows'])
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
