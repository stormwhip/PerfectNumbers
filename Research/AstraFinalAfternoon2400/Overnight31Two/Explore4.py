import sys, math
sys.path.insert(0,"Research/AstraFinalAfternoon2400/ThirtyOne")
from Replay import state
from math import log10, gcd
res=[4,6,130,150,172,178,192,222,240,250,280,282]
import sympy
L3=log10(3)
for h in res:
    row=((31,2),(331,h)); x,s,d,bs,ok=state(row)
    lx=log10(x); ld=log10(d)
    print(f"h={h:4d} log10X={lx:9.3f} log10D={ld:9.3f} XD+2049lg3={lx+ld+2049*L3:10.3f}  XD+2051lg3={lx+ld+2051*L3:10.3f}")
    # small roots
    dd=d; fac=[]
    for p in sympy.primerange(2,400000):
        if dd%p==0:
            e=0
            while dd%p==0: dd//=p; e+=1
            fac.append((p,e))
    print("     small factor roots:",fac," remaining digits",len(str(dd)), "prime?", sympy.isprime(dd) if len(str(dd))<2000 else "?")
