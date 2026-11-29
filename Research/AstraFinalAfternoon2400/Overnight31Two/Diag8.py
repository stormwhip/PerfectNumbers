import sys, time
sys.path.insert(0,"Research/AstraFinalAfternoon2400/Overnight31Two")
import EcppGen as E, sympy
from math import isqrt, gcd
ns=[455707818302318940319193720669368284177191057,
7782174191810744518639253186507963804798905197224161119519819313]
for n in ns:
    print("n bits",n.bit_length())
    hasse=(isqrt(isqrt(n))+2)**2
    for D,(j,d) in E.CM.items():
        rep=E.repr_4n(n,D)
        found=None
        if rep:
            t0,v=rep
            for sign in (1,-1):
                t=sign*t0
                if t*t>=4*n: continue
                m=n+1-t
                if m<=0 or gcd(m,n)!=1: continue
                if sympy.isprime(m): found=('mprime',m.bit_length()); continue
                got=E.split_cofactor(m,budget=4.0)
                if got:
                    fs,fq=got
                    if fq>hasse and fq<n: found=('q',fq.bit_length(),'s',fs.bit_length())
        print(" ",D,"rep",rep is not None,"found",found)
