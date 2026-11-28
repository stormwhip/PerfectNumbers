import gzip,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
W=Path('Research/AstraFinalAfternoon2400/Overnight7ThirtyFour')
d=json.loads(gzip.decompress((W/'Sealed7x34.json.gz').read_bytes()))
bad=json.load(open(W/'Work/badprimes.json'))
for b in bad:
    book=__import__('audit7x34_lib',fromlist=['PrimeBook']).PrimeBook(d['ecpp'],d['pocklington'])
    try:
        r=book.certify(b); print('bad bits',b.bit_length(),'certified',r,'ecpp',len(book.used_ecpp),'pock',len(book.used_pock))
    except Exception as e:
        print('bad bits',b.bit_length(),'NOT certifiable:',repr(e)[:120])
def rd(name):
    try:
        t=open(W/'Work'/name,encoding='utf-8',errors='replace').read()[:700]
        return t.encode('ascii','ignore').decode('ascii')
    except Exception as e: return 'ERR %r'%e
for n in ('clean.log','clean2.log','prunecerts3.log','prune2.log','f46b.log','sealer4.log'):
    print('=====',n); print(rd(n))
