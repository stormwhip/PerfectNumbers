import json,sys,time
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
W=Path('Research/AstraFinalAfternoon2400/Overnight7ThirtyFour')
for name in ('78','72','66','60'):
    p=W/'Work/certs'/(name+'.json')
    if not p.exists(): continue
    d=json.load(open(p))
    f=d['f']; rows=((7,34),(L.T,f))
    t0=time.time()
    s=L.State(rows)
    a=L.Forest(s,d['roots'],d['owners'],d['head']).lower()
    b=L.exact_absence_bound(rows,d['roots'],d['owners'],d['head'],L.BANS)
    print(f,'claimed',d['bound_C'],d['bound_absence'],'mine',L.floor10(a),L.floor10(b),
          'owners',len(d['owners']),'roots',len(d['roots']),'secs',round(time.time()-t0,1),flush=True)
