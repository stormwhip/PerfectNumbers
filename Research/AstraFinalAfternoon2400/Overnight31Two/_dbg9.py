import sys, time
sys.path.insert(0,"Research/AstraFinalAfternoon2400/Overnight31Two")
import EcppGen as E, sympy
from math import gcd, isqrt
n=455707818302318940319193720669368284177191057
hasse=(isqrt(isqrt(n))+2)**2
for D,(j,d) in E.CM.items():
    rep=E.repr_4n(n,D)
    if rep is None: continue
    t0,v=rep
    for sign in (1,-1):
        t=sign*t0
        if t*t>=4*n: continue
        m=n+1-t
        if m<=0 or gcd(m,n)!=1: continue
        got = (1,m) if sympy.isprime(m) else E.split_cofactor(m,budget=6.0)
        if got is None:
            print("D",D,"sign",sign,"m bits",m.bit_length(),"split FAILED"); continue
        s,q=got
        print("D",D,"sign",sign,"s bits",s.bit_length(),"q bits",q.bit_length(),"q>hasse",q>hasse,"q<n",q<n)
        if not(q>hasse and q<n): continue
        cnt=0
        for c in E.curve_from_j(n,j):
            cnt+=1
            for _ in range(3):
                P=c.point()
                if P is None: break
                U=c.mul(s,P)
                if U is None: continue
                if c.mul(q,U) is None:
                    print("   CURVE HIT after",cnt,"curves a=",c.a,"b=",c.b)
                    raise SystemExit
        print("   no curve hit; tried",cnt)
