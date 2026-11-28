import sys, json, subprocess
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, valuation
from PivotCheck import C
import cProfile
sys.path.insert(0, str(HERE))
import BankBuild as BBmod
# rebuild as before (deterministic) to inspect
sys.path.insert(0,str(HERE))
BBmod.BANK=BBmod.Bank(); keys=BBmod.load_cert_keys()
b=BBmod.Builder(280,[3,341895312739,72048099209171],keys,budget=5000,depth=20)
val,head,closed=b.run(rounds=40,timelimit=600)
BBmod.BANK.close()
s=b.s
print("digits",len(str(val))-1,"head",head,"nodes",len(b.parent))
F=C.Forest(s,list(b.roots),list(b.parent.items()),head,record=True)
bb,w=F.lower()
for z,v in F.c.items():
    print("root",z,"v",v,"node0 digits",len(str(F.node(z,v,0)))-1,"kids",len(F.kids[z]))
print("witness:")
for (z,f,Cc) in F.witness(w):
    print("  ",z,"f",f,"Cdigits",len(str(Cc)) if Cc else 0,"kids",len(F.kids.get(z,())))
json.dump({'owners':sorted([q,z] for q,z in b.parent.items()),'roots':list(b.roots),'head':head},open(HERE/"inspect280.json","w"))
