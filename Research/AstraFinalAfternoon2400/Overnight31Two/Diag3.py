import sys, json
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, valuation
from PivotCheck import C
for h in [172,280,150]:
    d=json.loads((HERE/f"Work/best_{h}.json").read_text())
    s=C.State([(31,2),(331,h)])
    roots=d["roots"]; owners=[tuple(x) for x in d["owners"]]; head=d["head"]
    F=C.Forest(s,roots,owners,head,record=True)
    b,w=F.lower()
    print("="*60)
    print("h",h,"base10",len(str(s.X*s.D))-1,"bound10",len(str(b))-1,"need",2400-len(str(b))+1,"head",head,"owners",len(owners),"roots",roots)
    for z,v in F.c.items():
        print("  root",z,"v",v,"node digits",len(str(F.node(z,v,0)))-1,"kids",len(F.kids.get(z,())))
    print("  witness:")
    for (z,f,Cc) in F.witness(w):
        print("   z",z,"f",f,"Cdigits",len(str(Cc)) if Cc else 0,"kidcount",len(F.kids.get(z,())))
