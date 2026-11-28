import sys, json, subprocess
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, BANNED, valuation
from PivotCheck import C
d=json.loads((HERE/"bank_h282.json").read_text())
s=C.State([(31,2),(331,282)])
roots=d["roots"]; owners=[tuple(x) for x in d["owners"]]
print("roots",roots,"owners",len(owners),"head",d["head"])
F=C.Forest(s,roots,owners,d["head"],record=True)
b,w=F.lower()
print("digits",len(str(b))-1,"witness",w)
for (z,f,Cc) in F.witness(w):
    print("path node",z,"f",f,"Cdigits",len(str(Cc)) if Cc else 0)
