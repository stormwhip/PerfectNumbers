"""Q536/K148-only exact mass variant with a single certified owner hint."""
from math import isqrt,prod
from OwnerProfile145 import baseline,PROFILE,EXTRA
from SmallBudget import BAN,D,P,S,need,sig,verify
from SatellitePrimes import certified
from DeepMediumCutoff import BOTH_R,BOTH_PIN,pinned

Q=10**536
K=10**148
R,A,T=3500201,4,689261
QUOTIENT=43553027765095258741
FRONTIER={3:102,5:2,43:4,R:A,109:12,271:6,331:6}


def hint():
    need(T<Q and T<BOTH_R and T not in (P,S) and T not in BAN and T not in FRONTIER and
         certified(T) and all(T%d for d in range(2,isqrt(T)+1)) and D%T==238604 and
         sig(R,A)==5*T*QUOTIENT,'K148 isolated hint not certified')
    m=prod(r**a for r,a in FRONTIER.items())
    need(K//m==114695021259 and T*T==475080726121 and m*T*T>K,'K148 frontier unexpectedly unresolved')
    return (R,A,T)


def execute(k,q):
    need((k,q)==(K,Q),'owner hint overlay limited to Q536/K148')
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    hints,_=baseline(Q)
    need(all(r not in (P,S) and r<Q and certified(r) and D%r and a>0 and a%2==0 for r,a in PROFILE.items()),'bad selected profile')
    for (r,a),ps in EXTRA.items():
        need(PROFILE.get(r)==a and all(p<Q and D%p and certified(p) and sig(r,a)%p==0 for p in ps),'bad profile hint')
        hints[r,a]=sorted(set(hints.get((r,a),()))|set(ps))
    old_sat=sorted({p for ps in hints.values() for p in ps if p>=BOTH_R})
    r,a,t=hint()
    need(t not in hints.get((r,a),()),'K148 hint was already in the baseline')
    hints[r,a]=sorted(set(hints.get((r,a),()))|{t})
    sat=sorted({p for ps in hints.values() for p in ps if p>=BOTH_R})
    need(old_sat==sat,'single exact hint changed satellite scope')
    met=verify(K,extras=hints,eu_min=Q,owner_cap=BOTH_R-1,block_roughness=BOTH_R,satellites=sat,distinct_free=True)
    return dict(Q=str(Q),K=str(K),owner_cap=BOTH_R-1,both=BOTH_PIN,satellites=sat,
                frontier_hint=(r,a,t),mass=met)


if __name__=='__main__':
    print('PASS exact one-frontier hint',hint())
