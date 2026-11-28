import sys, time
sys.path.insert(0,"Research/AstraFinalAfternoon2400/Overnight31Two")
import EcppGen as E, sympy
from math import gcd, isqrt
n=455707818302318940319193720669368284177191057
hasse=(isqrt(isqrt(n))+2)**2
print("hasse bits",hasse.bit_length())
for D in (-4,):
    rep=E.repr_4n(n,D)
    print("rep",rep)
    t0,v=rep
    for sign in (1,-1):
        t=sign*t0
        m=n+1-t
        print("sign",sign,"m bits",m.bit_length(),"m prime",sympy.isprime(m))
        t1=time.time()
        fac=sympy.factorint(m, limit=10**6, use_rho=True, use_pm1=True, use_ecm=True)
        print("  factorint t",round(time.time()-t1,1),"factors",{str(k):e for k,e in fac.items()})
