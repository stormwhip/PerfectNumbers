"""Fix least-prime height on the 30 remaining two highest positive layers."""
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1LeastPrimeReturns import CAP,F,S,R,state,load,discount,prepaid_ratio,tree,divisors,sieve,strip,components,cyclo,iroot


def run():
    return project((190,192))


def project(heights,restriction=None):
    assert __debug__
    road,frac,ab,ret,orig=(load(n+'Receipt.json') for n in ('H1PositiveRoadblocks','H1FractionalCarrier','H1LeastPrimeAbundance','H1LeastPrimeReturns','H1F18'))
    assert all(z['scope']==[18,1] for z in (road,frac,ab,ret,orig)) and F[S]==1 and S%4==1
    assert heights==tuple(sorted(set(heights))) and all(e>=6 and e%2==0 and e in orig['v3_open'] and e in frac['survivors'] for e in heights)
    assert restriction is None or set(restriction)==set(heights)
    ps=sieve(CAP); root=tree(ps); bans=set(orig['conditional_bans']); banprod=prod(bans)
    old={e:set(qs) for e,qs in ab['excluded']}; earlier={e:set(qs) for e,qs in ret['excluded']}
    limits={e:(L,n) for e,L,n,*_ in road['bounds']}; counts={e:n for e,n,*_ in ret['heights']}
    cuts=[]; results=[]; yield_rows=[]; trials=0
    thresholds=(401,809,1201,1601,1999,3001,4001,6007,8009,12007,16001)
    assert max(thresholds)<CAP
    from bisect import bisect_left
    ds={M:{p:discount(p,M) for p in ps[:bisect_left(ps,M)] if p%3==1 and p not in F and p not in bans} for M in thresholds}
    for e in heights:
        f={**F,3:e}; X,out,D=state(f)
        named=set(divisors(D,root)); assert named.isdisjoint({*f,2,*bans})
        L,n=limits[e]; assert L<=CAP
        opts=[q for q in ps if 2<q<L and q not in f and q not in named and q not in bans]
        skip=old.get(e,set()); skip2=earlier.get(e,set()); assert len(opts)==n and skip.isdisjoint(skip2) and skip|skip2<=set(opts)
        labels=[q for q in opts if q not in skip|skip2]; assert len(labels)==counts[e]
        complete=True
        if restriction is not None:
            requested=restriction[e]; allowed=set(requested)
            assert len(requested)==len(allowed) and allowed<=set(labels)
            complete=len(allowed)==len(labels)
            labels=[q for q in labels if q in allowed]
        leave=[]; dead=[]
        for q in labels:
            suffix={M:prod(v for p,v in ds[M].items() if p>q) for M in thresholds}
            ex=2; placed=q*q; qlive=[]; qstats={}
            # XD and the extra ordinary row are initially disjoint.
            assert D%q
            while X*D*placed<=R.B:
                trials+=1; trial={**f,q:ex}; sig=R.C.sigma(q,ex); local=state(trial)
                def note(cat):qstats[cat]=qstats.get(cat,0)+1
                if local is None or gcd(sig,banprod)>1:note('fixed_output');ex+=2;placed*=q*q;continue
                x,o,d=local
                # Below q the only extra nonfixed primes allowed were named
                # by the original roadblock. Force absence of any other.
                supp=tuple(divisors(d,root)); vals={p:R.C.valuation(d,p) for p in supp}
                assert len(vals)==len(supp) and set(vals).isdisjoint({*trial,2,*bans}) and named<=vals.keys()
                if any(p<q and p not in named for p in supp):note('least_prime');ex+=2;placed*=q*q;continue
                known=prod(p**(c+c%2) for p,c in vals.items()); rough=strip(d,supp)
                assert gcd(rough,root[0])==1 and rough*prod(p**c for p,c in vals.items())==d
                if x*known*rough>R.B:note('mass');ex+=2;placed*=q*q;continue
                mins={p:c+c%2 for p,c in vals.items()}
                if o*prod(R.C.sigma(p,h) for p,h in mins.items())>2*x*known:note('abundance');ex+=2;placed*=q*q;continue
                blocks=components([strip(a,(*trial,2,*supp)) for p,h in trial.items() for a in cyclo(p,h+1)])
                assert prod(blocks)==rough
                rough*=(CAP+1)**sum(isqrt(v)**2!=v for v in blocks)
                gap=e-R.C.valuation(o,3); assert gap>=0
                for M in thresholds:
                    b=max(t for t in range(12) if CAP**(12-t)>=M**12)
                    w=Fraction(b,12); assert CAP**(w.denominator-w.numerator)>=M**w.denominator
                    a=suffix[M]*prod(prepaid_ratio(p,M,c)/ds[M].get(p,1) if p>q else prepaid_ratio(p,M,c)
                        for p,c in vals.items() if p%3==1)
                    if x*known*M**(2*gap)*iroot(rough**w.numerator,w.denominator)*a.numerator>R.B*a.denominator:
                        note('return');break
                else:qlive.append(ex)
                ex+=2;placed*=q*q
            if qlive:leave.append([q,qlive])
            else:dead.append(q)
            results.append([e,q,qstats,ex])
        if complete and not leave:cuts.append(e)
        yield_row=[e,dead,leave]
        yield_rows.append(yield_row)
    return dict(scope=[18,1],selected=list(heights),closed_heights=cuts,records=results,complements=yield_rows,trials=trials)


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1LeastPrimeExactReceipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
