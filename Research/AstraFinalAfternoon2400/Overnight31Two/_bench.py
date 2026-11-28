import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(HERE),str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126"),str(R/"AstraFinalAfternoon2400/Audit")]
from PivotCheck import C, exact_leaf
import runpy
PR=runpy.run_path(str(R/'NightSevenForest/Release/PrimeCheck.py'))
# reuse Audit/Check31Forest.forest implementation
import importlib.util
spec=importlib.util.spec_from_file_location("c31", str(R/"AstraFinalAfternoon2400/Audit/Check31Forest.py"))
m=importlib.util.module_from_spec(spec)
try:
    spec.loader.exec_module(m)
except SystemExit:
    pass
d=json.loads((HERE/"Work/best_172.json").read_text())
row=((31,2),(331,172))
s=C.State(list(row))
t0=time.time()
b=C.Forest(s,d["roots"],{q:z for q,z in d["owners"]},d["head"]).lower()[0]
print("C.Forest digits",len(str(b))-1,"t",round(time.time()-t0,1))
