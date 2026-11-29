"""Freeze local prime chain book, reusing on-disk chains without writing outside this directory."""
import sys,json,gzip,subprocess
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path(__file__).resolve().parent;R=S.parents[2];U=R/'UnifiedEvening2400'; ROOT=R.parent

def build():
    want=set()
    for n in ('r','r-30','r-46'):
        d=json.loads((S/(n+'.json')).read_bytes());want.update(d['roots']);want.update(p for p,q in d['owners'])
    large=sorted(q for q in want if q>=2**64);book={}
    for d in (U/'TwoPivots/Chains',R/'NightOrder/ECPP'):
        for q in large:
            key=str(q);f=d/(sha256(key.encode()).hexdigest()[:24]+'.json.gz')
            if key not in book and f.exists():book[key]=json.load(gzip.open(f))
    for f in [*(U/'Hybrid').glob('*Chains*.json'),*(U/'Hybrid').glob('*276*.json.gz'),*(R/'AstraFinalAfternoon2400/Overnight19276').glob('*.json.gz')]:
        d=json.loads(gzip.decompress(f.read_bytes()) if f.suffix=='.gz' else f.read_bytes());d=d.get('ecpp',d) if isinstance(d,dict) else {}
        for q in large:
            if str(q) in d:book[str(q)]=d[str(q)]
    need=[q for q in large if str(q) not in book];print('need',len(need),'of',len(large),flush=True)
    def gp(q):
        h=subprocess.run(['wsl','--exec','./Research/UnifiedEvening2400/B/Discovery/usr/bin/gp','-fq'],input=f'default(parisizemax,1000000000);\nprint(primecert({q}));\n',text=True,capture_output=True,check=True,cwd=ROOT)
        return json.loads(next(l for l in h.stdout.splitlines() if l.startswith('[[')))
    with ThreadPoolExecutor(max_workers=3) as ex:
        for q,d in zip(need,ex.map(gp,need)):book[str(q)]=d
    (S/'Book.json.gz').write_bytes(gzip.compress(json.dumps(book,separators=(',',':')).encode(),mtime=0));print('sealed',len(book),flush=True)
if __name__=='__main__':build()
