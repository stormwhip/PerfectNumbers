import sys, json, time
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import sigma
keys=[int(x) for x in (HERE/"ecpp_keys.txt").read_text().split()]
print("keys",len(keys),flush=True)
def scan(z,f):
    e=f+1
    return [q for q in keys if pow(z,e,q)==1 and (z-1)%q]
t0=time.time()
for z in [3,37861,63601,263,5503,77291,9343,25951,359,1830611537,1321,151]:
    tot=0
    for f in range(2,42,2):
        hits=scan(z,f)
        if hits:
            print("z",z,"f",f,"hits",[(len(str(q)),q) for q in hits][:6],flush=True)
            tot+=len(hits)
    print("z",z,"total hits",tot,"t",round(time.time()-t0,1),flush=True)
