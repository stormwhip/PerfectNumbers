import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest, sigma_odd, valuation
import sympy
for h in [172,280]:
    d=json.loads((HERE/f"Work/best_{h}.json").read_text())
    s=C.State([(31,2),(331,h)])
    roots=d["roots"]; owners=[tuple(x) for x in d["owners"]]; head=d["head"]
    ff=FastForest(s,roots,owners,head,record=True)
    v,mark=ff.lower()
    print("="*50); print("h",h,"bound10",len(str(v))-1,"head",head,"owners",len(owners))
    for (z,f,Cv) in list(ff.witness(mark)):
        print("  z",z,"f",f,"Cbits",Cv.bit_length() if Cv else 0,"Cdigits",len(str(Cv)) if Cv else 0,
              "prime?",sympy.isprime(Cv) if Cv and Cv>1 else None,"kids",len(ff.kids.get(z,())))
