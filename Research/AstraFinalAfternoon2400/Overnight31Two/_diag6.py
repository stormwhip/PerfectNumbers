import sys, json
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
import Attach
Attach.load_gen()
from Grow31 import ROOTS
g=Attach.Attach(280,ROOTS[280],head=256,maxtime=60,start=str(HERE/"Work/best_280.json"),maxnew=5)
print("loaded owners",len(g.ff.owners),"best",len(str(g.best_v))-1)
v,added,moved,wit=g.step()
print("step v",len(str(v))-1,"added",added,"moved",moved,"wit",wit,"newchains",g.added_big)
print("tried",list(g.tried)[:3])
v2,added2,moved2,wit2=g.step()
print("step2 v",len(str(v2))-1,"added",added2,"newchains",g.added_big)
