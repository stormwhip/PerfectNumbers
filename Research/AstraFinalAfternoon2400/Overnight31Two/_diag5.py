import sys, json
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest, sigma_odd
import sympy
for h,pz,pf in [(280,438551,10),(280,577451570873,12),(172,35747,16)]:
    d=json.loads((HERE/f"Work/best_{h}.json").read_text())
    s=C.State([(31,2),(331,h)])
    owners=[tuple(x) for x in d["owners"]]
    ff=FastForest(s,d["roots"],owners,d["head"],record=True)
    v,mark=ff.lower()
    Cv=ff.entry(pz,pf)[1]
    print("h",h,"z",pz,"f",pf,"Cbits",Cv.bit_length(),"prime",sympy.isprime(Cv))
    print("  divides D?", s.D % Cv == 0 if Cv<10**40 else "big", "safe?", (Cv>2 and Cv not in s.rows and Cv not in s.bad and s.D % Cv != 0))
    print("  S%Cv:", sigma_odd(pz,pf) % Cv, "in owners?", Cv in ff.owners)
