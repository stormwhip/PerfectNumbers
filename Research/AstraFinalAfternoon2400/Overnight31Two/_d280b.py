import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest
import sympy, EcppGen
d=json.loads((HERE/"Work/best_280.json").read_text())
s=C.State([(31,2),(331,280)])
ff=FastForest(s,d["roots"],[tuple(x) for x in d["owners"]],d["head"],record=True)
v,mark=ff.lower()
for (z,f,Cv) in ff.witness(mark):
    if z==577451570873 and Cv>2**64:
        print("prime digits",len(str(Cv)),"in owners?",Cv in ff.owners)
        t=time.time(); rows=EcppGen.make_chain(Cv)
        print("chain","OK depth "+str(len(rows)) if rows else "FAILED","t",round(time.time()-t,1))
