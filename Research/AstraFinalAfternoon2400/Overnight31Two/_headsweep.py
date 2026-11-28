import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from PivotCheck import C
from FastForest import FastForest
for h in [172,280,282,130,150,250]:
    fp=HERE/f"Work/best_{h}.json"
    if not fp.exists(): continue
    d=json.loads(fp.read_text())
    s=C.State([(31,2),(331,h)])
    owners=[tuple(x) for x in d["owners"]]
    best=(0,None)
    for head in (64,96,128,160,192,224,256,320,384,512):
        ff=FastForest(s,d["roots"],owners,head,record=False)
        v,_=ff.lower()
        if v>best[0]: best=(v,head)
        print(" h",h,"head",head,"digits",len(str(v))-1,flush=True)
    print("BEST h",h,"digits",len(str(best[0]))-1,"head",best[1],flush=True)
