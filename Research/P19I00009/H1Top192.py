"""Joint return capacity and fractional mass for the four v3=192 pairs."""
from fractions import Fraction
from math import gcd,isqrt,prod
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from H1LeastPrimeExact import CAP,F,S,R,state,load,discount,tree,divisors,sieve,strip,components,cyclo,iroot


def run():
    assert __debug__
    prior,orig=load('H1LeastPrimeExactReceipt.json'),load('H1F18Receipt.json')
    assert prior['scope']==orig['scope']==[18,1] and 192 in orig['v3_open'] and F[S]==1 and S%4==1
    rows=[live for e,dead,live in prior['complements'] if e==192]
    assert rows==[[[59,[2]],[71,[2]],[73,[2]],[97,[2]]]]
    outrows=project(192,rows[0],orig['conditional_bans'])
    return dict(scope=[18,1,192],rows=outrows,remaining=[r['prime'] for r in outrows if not r['cut']])


def project(height,rows,absent):
    ps=sieve(CAP); root=tree(ps); bans=set(absent); bprod=prod(bans)
    base={**F,3:height}; _,_,D0=state(base); original=set(divisors(D0,root))
    outrows=[]
    for q,hs in rows:
        assert D0%q and len(hs)==len(set(hs)) and all(e>=2 and e%2==0 for e in hs)
    for q,e in ((q,e) for q,hs in rows for e in hs):
        fixed={**base,q:e}; X,out,D=state(fixed)
        named=tuple(divisors(D,root)); val={p:R.C.valuation(D,p) for p in named}
        assert len(val)==len(named) and set(val).isdisjoint({*fixed,2,*bans}) and original<=val.keys()
        assert all(p>q or p in original for p in named)
        debt=tuple(e0-R.C.valuation(out,p) for p,e0 in fixed.items()); assert min(debt)>=0
        k3=tuple(fixed).index(3)
        guards=tuple(p**(d+1) for p,d in zip(fixed,debt))
        rough=strip(D,named); assert rough*prod(p**c for p,c in val.items())==D and gcd(rough,root[0])==1
        blocks=components([strip(a,(*fixed,2,*named)) for p,h in fixed.items() for a in cyclo(p,h+1)])
        assert prod(blocks)==rough
        rough*=(CAP+1)**sum(isqrt(a)**2!=a for a in blocks)
        cpay={p:c+c%2 for p,c in val.items()}; mass=X*prod(p**c for p,c in cpay.items())
        # Precompute every individually affordable exact owner column; do
        # not reserve rough mass here, since later it also pays returns.
        local_bans=bprod*prod(p for p in ps if 2<p<q and p not in fixed and p not in original)
        cols={}
        for p,c in cpay.items():
            opts=[]; extra=1
            while mass*extra<=R.B:
                z=R.C.sigma(p,c)
                if gcd(z,local_bans)==1 and all(z%g for g in guards):
                    # A locally unknown prime below q is forbidden, even
                    # when an ordinary named owner's sigma demands it.
                    opts.append((tuple(R.C.valuation(z,r) for r in fixed),extra))
                c+=2;extra*=p*p
            cols[p]=opts
        rejects=[]; floors=[]
        for L in (401,809,1201,1601,1999,3001,4001,6007,8009,12007,16001):
            w=Fraction(max(b for b in range(24) if CAP**(24-b)>=L**24),24)
            d=prod((discount(p,L) for p in ps if q<p<L and p%3==1 and p not in val and p not in fixed and p not in bans),start=Fraction(1))
            unit=mass*L**(2*debt[k3])*iroot(rough**w.numerator,w.denominator)*d
            tab={tuple(0 for p in fixed):Fraction(1)}
            for p,col in sorted(cols.items(),reverse=True):
                vals=tuple((a,Fraction(x,L**(2*a[k3]))) for a,x in col)
                tmp={}
                for a,x in tab.items():
                    for b,y in vals:
                        ret=tuple(i+j for i,j in zip(a,b))
                        if all(i<=j for i,j in zip(ret,debt)):
                            z=x*y
                            if ret not in tmp or z<tmp[ret]:tmp[ret]=z
                tab=tmp
                if not tab:break
            if not tab or unit*min(tab.values())>R.B:rejects.append(L); break
            v=unit*min(tab.values()); floors.append([L,len(str(v.numerator//v.denominator))-1,len(tab)])
        outrows.append(dict(prime=q,exponent=e,owners=len(cols),cut=rejects,floors=floors))
    return outrows


if __name__=='__main__':
    z=run()
    if '--check' in sys.argv:assert z==load('H1Top192Receipt.json')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
