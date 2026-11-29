import gzip,json,sys,time
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import Audit7X34Lib as L
W=Path('Research/AstraFinalAfternoon2400/Overnight7ThirtyFour')
d=json.loads(gzip.decompress((W/'Sealed7x34.json.gz').read_bytes()))
for rec in d['records']:
    f=rec['f']; rows=tuple(tuple(x) for x in rec['P']); t=rec['tree']
    s=L.State(rows); t0=time.time()
    a=L.Forest(s,t['roots'],t['owners'],t['head']).lower()
    b=L.exact_absence_bound(rows,t['roots'],t['owners'],t['head'],L.BANS)
    print('sealed f=%2d roots=%d owners=%d A=10^%d B=10^%d strict=%s secs=%.1f'%(
        f,len(t['roots']),len(t['owners']),L.floor10(a),L.floor10(b),min(a,b)>L.B,time.time()-t0),flush=True)
# compare old certs if available
for f in (46,58,66,72,78):
    p=W/'Work/certs'/(str(f)+'.json')
    if p.exists():
        c=json.load(open(p))
        print('workcert f=%d owners=%d roots=%d claimed=%s mtime'%(f,len(c['owners']),len(c['roots']),c.get('bound_C')),time.strftime('%H:%M',time.localtime(p.stat().st_mtime)))
print('badprimes:',open(W/'Work/Badprimes.json').read()[:300])
print('Clean.log:',open(W/'Work/Clean.log').read()[:500])
print('Prunecerts3.log:',open(W/'Work/Prunecerts3.log').read()[:600])
print('Prune2.log:',open(W/'Work/Prune2.log').read()[:600])
