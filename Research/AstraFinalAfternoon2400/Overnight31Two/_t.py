import sys, time, json
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, valuation
from PivotCheck import C
from collections import defaultdict
trees=json.loads((HERE/"forest_harvest.json").read_text())
state=C.State([(31,2),(331,4)])
roots=[3,5,37861,63601]
count=0; ev=0
t0=time.time()
for t in trees:
    nodes=set(t['roots']); nodes.update(q for q,_ in t['owners'])
    if not set(roots)<=nodes: continue
    kids=defaultdict(list)
    for q,z in t['owners']: kids[z].append(q)
    edges=[]; stack=list(roots); seen=set(); ok=True
    while stack:
        z=stack.pop()
        if z in seen: ok=False; break
        seen.add(z)
        for q in kids.get(z,()): edges.append((q,z)); stack.append(q)
    if not ok: continue
    count+=1
    if len(edges)<600: continue
    if ev<5:
        F=C.Forest(state,roots,edges,t['head'],record=True)
        b,w=F.lower(); ev+=1
        print("eval",ev,"edges",len(edges),"head",t['head'],"digits",len(str(b))-1,"t",round(time.time()-t0,2))
    if count%3000==0: print("count",count,"t",round(time.time()-t0,1),flush=True)
print("total covering",count,"time",round(time.time()-t0,1))
