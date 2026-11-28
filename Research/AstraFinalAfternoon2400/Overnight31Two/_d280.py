import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest, sigma_odd
import sympy
d=json.loads((HERE/"Work/best_280.json").read_text())
s=C.State([(31,2),(331,280)])
owners=[tuple(x) for x in d["owners"]]
ff=FastForest(s,d["roots"],owners,d["head"],record=True)
v,mark=ff.lower()
print("h280 bound",len(str(v))-1,"head",d["head"])
for (z,f,Cv) in ff.witness(mark):
    print("  z",z,"f",f,"Cdigits",len(str(Cv)) if Cv else 0,"prime",sympy.isprime(Cv) if Cv and Cv>1 else None,flush=True)
import EcppGen
p=207119481319690861615584157474377019039528828227928181941347988180424320113550312110881137932607317442433
# find actual 469-bit residual from forest
for (z,f,Cv) in ff.witness(mark):
    if Cv and Cv>2**64 and sympy.isprime(Cv):
        print("testing chain for",z,f,len(str(Cv)),flush=True)
        t=time.time(); rows=EcppGen.make_chain(Cv)
        print("  chain", "OK depth "+str(len(rows)) if rows else "FAILED","t",round(time.time()-t,1),flush=True)
        break
