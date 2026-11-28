import sys, time
sys.path.insert(0,"Research/AstraFinalAfternoon2400/Overnight31Two")
import EcppGen as E, sympy
from math import gcd
n=int(sympy.randprime(2**199,2**200))
print("n bits",n.bit_length())
hasse=(E.isqrt(E.isqrt(n))+2)**2
for D,(j,d) in E.CM.items():
    rep=E.repr_4n(n,D)
    if rep is None:
        print(D,"no rep"); continue
    t0,v=rep
    outs=[]
    for sign in (1,-1):
        t=sign*t0
        if t*t>=4*n: continue
        m=n+1-t
        isp=sympy.isprime(m)
        got=E.split_cofactor(m,budget=6.0)
        outs.append((sign,m.bit_length(),isp,None if got is None else (got[1].bit_length(),sympy.isprime(got[1]))))
    print(D,"t0",t0,"outs",outs)
