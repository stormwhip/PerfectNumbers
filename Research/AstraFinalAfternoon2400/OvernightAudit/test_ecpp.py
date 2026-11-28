import gzip,json,sys,time
from pathlib import Path
sys.path.insert(0,'Research/AstraFinalAfternoon2400/OvernightAudit')
import audit7x34_lib as L
P=Path('Research/AstraFinalAfternoon2400/Propagation')
for tag in 'abcdef':
    raw=(P/f'Reserved438x12-orbit48root34{tag}.json.gz').read_bytes()
    pack=json.loads(gzip.decompress(raw)); ecpp=pack['ecpp']
    book=L.PrimeBook(ecpp,{})
    t0=time.time()
    for k in ecpp:
        assert book.certify(int(k))
    print(tag,'subjects',len(ecpp),'all certified, used',len(book.used_ecpp),'secs',round(time.time()-t0,1),flush=True)
# masks packet
raw=(P/'Reserved438x12-orbit48root34m.json.gz').read_bytes(); pack=json.loads(gzip.decompress(raw))
book=L.PrimeBook(pack['ecpp'],{}); t0=time.time()
for k in pack['ecpp']: assert book.certify(int(k))
print('m subjects',len(pack['ecpp']),'certified secs',round(time.time()-t0,1))
