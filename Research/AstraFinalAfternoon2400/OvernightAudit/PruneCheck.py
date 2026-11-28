import gzip,json,sys
from pathlib import Path
W=Path('Research/AstraFinalAfternoon2400/Overnight7ThirtyFour')
d=json.loads(gzip.decompress((W/'Sealed7x34.json.gz').read_bytes()))
bad=json.load(open(W/'Work/Badprimes.json'))
print('badprimes count',len(bad),'bits',[b.bit_length() for b in bad])
used=set()
for rec in d['records']:
    t=rec['tree']; used|=set(t['roots'])|{q for q,_ in t['owners']}
print('bad intersect used:',[b for b in bad if b in used])
print('bad in ecpp:',[b for b in bad if str(b) in d['ecpp']])
print('bad in pock:',[b for b in bad if str(b) in d['pocklington']])
def rd(name):
    try: return open(W/'Work'/name,encoding='utf-8',errors='replace').read()[:900]
    except Exception as e: return 'ERR %r'%e
for n in ('Clean.log','Clean2.log','Prunecerts3.log','Prune2.log','F46B.log','Sealer4.log'):
    print('=====',n); print(rd(n))
