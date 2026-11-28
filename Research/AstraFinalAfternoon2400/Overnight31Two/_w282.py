import sys, json
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest, sigma_odd
import sympy
h=282
d=json.loads((HERE/"Work/best_282.json").read_text())
s=C.State([(31,2),(331,h)])
ff=FastForest(s,d["roots"],[tuple(e) for e in d["owners"]],d["head"],record=True)
v,mark=ff.lower()
print("h282 fastforest10",len(str(v))-1)
for (z,f,Cv) in ff.witness(mark):
    print(" z",str(z)[:30],"f",f,"Cdigits",len(str(Cv)) if Cv and Cv>1 else 0,"prime",bool(sympy.isprime(Cv)) if Cv and Cv>1 else None)
