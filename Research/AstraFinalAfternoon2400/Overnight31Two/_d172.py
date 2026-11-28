import sys, json
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest, sigma_odd
import sympy
d=json.loads((HERE/"Work/best_172.json").read_text())
s=C.State([(31,2),(331,172)])
owners=[tuple(x) for x in d["owners"]]
ff=FastForest(s,d["roots"],owners,d["head"],record=True)
v,mark=ff.lower()
S=sigma_odd(3152071073,18)
Cv=ff.entry(3152071073,18)[1]
print("S prime?",sympy.isprime(S),"S digits",len(str(S)))
print("C digits",len(str(Cv)) if Cv else 0,"C prime?",sympy.isprime(Cv) if Cv>1 else None)
print("S==C?",S==Cv)
U=s.X*s.D
import math
print("gcd(S,U) digits",len(str(math.gcd(S,U))),"S/gcd prime?",sympy.isprime(S//math.gcd(S,U)))
# owners list contains primes dividing S?
hits=[q for q in [x for x,_ in owners] if S%q==0]
print("owners dividing S:",len(hits), hits[:5])
