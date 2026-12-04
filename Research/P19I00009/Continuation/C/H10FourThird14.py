"""Cold h10 chi-four tertiary14: unique Euler exponent and exact fixed state."""
from argparse import ArgumentParser
from pathlib import Path
from math import gcd,prod
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourTertiary as A,Axis,Multi
from Scope import B,O,SIG,VP,T,S,state,PrimeRegistry
from DoubleSupport import support

E=A.G[4][4][-1]
Q=565577514683012517362412217903920221952323692285775095204621
F=(11,19,210869,Q)


def run():
    assert __debug__
    w=A.A.A.registry();r=PrimeRegistry(json.loads((HERE/'H10FourTertiaryPrimes.json').read_bytes())|json.loads((HERE/'H10FourThird14Prime.json').read_bytes()));auth=lambda p:w(p) or r(p)
    old=Axis.prime,Multi.prime,O.owner_registry;Axis.prime=Multi.prime=auth;O.owner_registry=lambda:auth
    try:
        h,p=A.A.A.H,A.A.A.P;t=A.R[4];k,x,rows,f,s=A.context(4,14,auth)
        assert auth(A.A.B) and SIG(p,4)%A.A.B==0 and SIG(A.A.B,4)==prod(A.F[4]) and all(auth(q) for q in A.F[4])
        assert 15%5==0 and SIG(t,4)==prod(A.G[4][4]) and all(auth(q) for q in A.G[4][4]) and SIG(t,14)%E==0
        assert E in f and all(auth(q) for q in F) and SIG(E,1)==2*prod(F)
        X,o,D=state(rows); c=VP(D,E); cap=B//(X*D);b=prod(s['absent_bases']);assert c==1
        a=[];j=c
        while E**(j-c)<=cap:
            z=SIG(E,j)
            if (j%2==0 or E%4==j%4==1) and gcd(z,b)==1 and all(VP(z,q)+VP(o,q)<=e for q,e in rows.items()):a.append(j)
            j+=1
        assert a==[1]
        y=x+((E,1),); rows=rows|{E:1}; z=prod(SIG(q,e) for q,e in rows.items())
        f=tuple(sorted(q for q in set(f)|set(F)|set(O.primes(5000)) if q not in rows and q!=2 and z%q==0));u=support(rows,f,auth)
        m=Axis.exact(h,y,f,banned=u['absent_bases']);assert m['scope']==k+[E,1]
        n=None;closed=m['closed'] or u['abundant']
        if not closed:
            n=Multi.mixed(h,rows,f,receivers=(T,S,p),banned=u['absent_bases']);assert n['scope']==m['scope'];closed=n['closed']
        return dict(scope=k,owner=str(E),axis=a,tail=j,forced_scope=m['scope'],output_factors=F,support=u,two_target=m,three_target=n,closed=closed)
    finally:Axis.prime,Multi.prime,O.owner_registry=old


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourThird14Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
