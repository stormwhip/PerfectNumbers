import gzip,json,sys,traceback
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
p=Path('Research/AstraFinalAfternoon2400/Overnight7ThirtyFour/Sealed7x34.json.gz')
d=json.loads(gzip.decompress(p.read_bytes()))
book=L.PrimeBook(d['ecpp'],d['pocklington'])
rec=[r for r in d['records'] if r['f']==46][0]
rows=tuple(tuple(x) for x in rec['P']); print('rows',rows)
live,X,D,n=L.exact_state(rows,L.BANS); print('live',live,'D digits',len(str(D)))
s=L.State(rows); print('conflict',s.conflict,'s.X==X',s.X==X,'s.D==D',s.D==D)
t=rec['tree']; roots=t['roots']; owners=[tuple(x) for x in t['owners']]; head=t['head']
print('roots',roots[:5],'owners',len(owners),'head',head)
try:
    L.validate_forest(s,roots,owners,head,book.certify)
    print('validate OK')
except Exception:
    traceback.print_exc()
