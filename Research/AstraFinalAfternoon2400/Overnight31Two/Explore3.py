import sys, json
sys.path.insert(0,"Research/AstraFinalAfternoon2400/ThirtyOne")
from Replay import state, valuation, B
from math import gcd, prod
import sympy

res=[4,6,130,150,172,178,192,222,240,250,280,282]
for h in res:
    row=((31,2),(331,h))
    x,s,d,blocks,ok=state(row)
    print("="*70)
    print("h=",h,"ok",ok,"Xd_digits",len(str(x*d)), "X_digits",len(str(x)),"D_digits",len(str(d)))
    print("v3(D)",valuation(d,3),"D=/=")
    # factor D with time limit by partial trial division first
    fac={}
    dd=d
    for p in sympy.primerange(2,10**6):
        while dd%p==0:
            fac[p]=fac.get(p,0)+1; dd//=p
    print("small factors",fac,"remaining digits",len(str(dd)))
    if dd>1:
        if sympy.isprime(dd):
            print("remaining is PRIME, digits",len(str(dd)))
        else:
            print("remaining COMPOSITE digits",len(str(dd)), "mindiv", sympy.factorint(dd, limit=10**6) if len(str(dd))<40 else "skip")
    print("sig3(D)v",valuation(d,3),"sigma331 factors of D = 3*sigma?")
    import sympy as sp
    sig=(331**(h+1)-1)//330
    print("check d == 3*strip(sig):", d == 3*sp.strip if False else None)
