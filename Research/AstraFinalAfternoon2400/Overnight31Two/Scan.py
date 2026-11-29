import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
t0=time.time()
db=json.loads((HERE/"ecpp_harvest.json").read_text())
keys=[int(k) for k in db]
print("db size",len(keys),"load",round(time.time()-t0,1))
sys.path[:0]=["Research/AstraFinalAfternoon2400/ThirtyOne","Research/Session20261126"]
from Replay import sigma, valuation

def scan(z,f,keys):
    out={}
    e=f+1
    for q in keys:
        if pow(z,e,q)==1:
            # q | z^e-1; need q not divide z-1 (order>1)
            if (z-1)%q==0: continue
            out[q]=1
    return out

for z,f in [(3,2),(3,6),(3,8),(3,10),(3,12),(3,18),(3,22),(13,2),(63601,2),(37861,2)]:
    t=time.time(); S=sigma(z,f)
    got=scan(z,f,keys)
    print("z",z,"f",f,"sigma digits",len(str(S)),"hits",len(got),"sizes",sorted(len(str(q)) for q in got)[-8:],"t",round(time.time()-t,2),flush=True)
