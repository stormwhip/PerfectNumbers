import json,sys,time
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
W=Path('Research/AstraFinalAfternoon2400/Overnight31Two/Work')
res=[4,6,130,150,172,178,192,222,240,250,280,282]
for h in res:
    p=W/('best_%d.json'%h)
    if not p.exists(): print('h',h,'no base best file',flush=True); continue
    d=json.load(open(p)); rows=((31,2),(331,h))
    t0=time.time(); live,X,D,n=L.exact_state(rows,(19,7,11)); s=L.State(rows)
    roots=d['roots']; owners=[tuple(x) for x in d['owners']]; head=d['head']
    bad_roots=[r for r in roots if D%r]
    bad_owner=[(q,z) for q,z in owners if D%q==0]
    try:
        a=L.Forest(s,roots,owners,head).lower()
        b=L.exact_absence_bound(rows,roots,owners,head,(19,7,11))
        print('h=%3d legal=%s roots=%d owners=%d head=%d badroots=%d badowners=%d A10^%d B10^%d claimed=%s pass=%s secs=%.1f'%(
            h,live,len(roots),len(owners),head,len(bad_roots),len(bad_owner),L.floor10(a),L.floor10(b),d.get('digits'),min(a,b)>L.B,time.time()-t0),flush=True)
    except Exception as exc:
        print('h',h,'EXC',repr(exc),flush=True)
