"""Exact short exterior Euler window finish for f18.h34 (no native engine)."""
from fractions import Fraction
from pathlib import Path
import json
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
import Exterior34 as V
from H34FactorScout import authenticate
from PairedPrice import root as iroot


def run():
    factors, reg=authenticate()
    inherited=V.O.owner_registry()
    V.O.owner_registry=lambda: (lambda p: inherited(p) or reg(p))
    Z=V.solve(factors)
    assert json.loads(json.dumps(Z))==json.loads((C/'Exterior34FactoredReceipt.json').read_bytes())
    X,D,_,g,k,owners,_,opts=V.ratio_data(V.FIX,V.HINTS+factors)
    blocks={i:a for _,i,a in V.parts(owners,D)}
    large=blocks[19]
    E=V.prod(min(x[1] for x in table) for table in opts.values())
    parity=V.prod(V.least(z) for i,z in blocks.items() if i!=19)
    emitter_budget=V.R.B//(X*(D//large)*E*parity)
    upgrade_budget=V.R.B//(X*D*E*parity)
    bank=V.losses(V.T,V.S,g,k,V.R.B//X,tuple(set(V.FIX)|set(owners)),False)[0]
    raw=Fraction(X*V.T**(2*g)*V.S**(2*k)*V.prod(owners.values()),bank)
    assert large%19 and V.R.C.sigma(V.T,18)%large==0
    total=[]
    for j,v,a,b,anon,named in Z['windows']:
        assert not named and anon==[19]
        M=V.T**j*V.S**v; a,b=int(a),int(b)
        fermat=0; orders=0; open_=[]
        for m in range(a,b+1,2):
            q=2*M*m-1
            if V.gcd(m,V.T*V.S)>1 or V.gcd(q,D)>1:continue
            if any(pow(x,q-1,q)!=1 for x in (2,3,5,7,11,13,17,19,23)):continue
            fermat+=1
            Wcap=emitter_budget//q
            min_H=Fraction(2*q*q)*raw/(3*V.R.B*M*M)
            Hmax=(3*emitter_budget-1)//(2*q*q)
            possible=[V.T**i*V.S**u for i in range(g-j+1) for u in range(k-v+1)
                      if min_H<=V.T**i*V.S**u<=Hmax]
            if not possible:continue
            # Once r^e>Z, at least one extra input factor r must be paid
            # on top of all X*D and every disjoint named/parity upgrade.
            if 2*q*min(possible)>3*large:
                rcap=min(V.isqrt(Wcap),upgrade_budget//q)
            else:rcap=V.isqrt(Wcap)
            assert q>Wcap.bit_length()+2
            # Exterior projection confines the ordinary emitter prime r to large.
            # qH<3W/2 ensures the cyclotomic size check is independent of Fermat.
            # For each d | q-1 and affordable d-1, inspect all primitive classes.
            for d in range(3,Wcap.bit_length()+2,2):
                if 3**(d-1)>Wcap:break
                if (q-1)%d:continue
                orders+=1
                # Only a real q prime needs to be eliminated. For one, finding
                # a generator with true order d certifies all primitive classes.
                gen=None
                divisors=[a for a in range(1,d) if d%a==0]
                for c in range(2,512):
                    s=pow(c,(q-1)//d,q)
                    if pow(s,d,q)==1 and all(pow(s,t,q)!=1 for t in divisors):
                        gen=s;break
                if gen is None:
                    open_.append([m,d,'no generator']);break
                # Even if r exceeds q, combine its primitive residue with
                # the independently required class 1 mod 38 and scan only
                # the affordable lifts, reporting long ranges as unknown.
                assert V.gcd(q,38)==1
                for i in range(1,d):
                    if V.gcd(i,d)!=1:continue
                    x=pow(gen,i,q)
                    root=x+q*((1-x)*pow(q,-1,38)%38)
                    hi=min(rcap,iroot(Wcap,d-1))
                    if root<3:root+=38*q
                    num=max(0,(hi-root)//(38*q)+1)
                    if num>4096:
                        open_.append([m,d,'long lift',num]);continue
                    for r in range(root,root+num*38*q,38*q):
                        if large%r==0:open_.append([m,d,str(r)])
                if open_ and open_[-1][0]==m:break
        total.append([j,v,(b-a)//2+1,fermat,orders,open_])
    return total

if __name__=='__main__':
    assert __debug__
    sys.set_int_max_str_digits(0)
    z=run()
    if '--check' in sys.argv:
        assert z==json.loads((C/'Exterior34FiniteReceipt.json').read_bytes())
        assert all(not x[-1] for x in z)
    print(json.dumps(z,indent=2))
