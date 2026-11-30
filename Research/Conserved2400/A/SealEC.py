"""Optional PARI ECPP discovery. Verify.py/checkers never use the executable."""
from pathlib import Path
import sys,json,subprocess,gzip,hashlib
P=Path(__file__).resolve().parent;pc=json.loads((P/'prime.json').read_text());ns=set();roots=P.parents[1]/'NightOrder'/'ECPP'
def walk(t):
 if not isinstance(t,dict):return
 if 'next' in t or 'second' in t:
  for v in t.get('next',t.get('second')).values():walk(v)
 else:
  for d,v in t['row'].values():ns.update(d);walk(v)
for fn in sys.argv[1:]:
 for f in P.glob(fn):walk(json.loads(f.read_text()))
fn=P/'ec.json';ec=json.loads(fn.read_text()) if fn.exists() else {};missing=[]
for n in sorted(ns):
 if n<2**64 or str(n) in pc or str(n) in ec:continue
 f=roots/(hashlib.sha256(str(n).encode()).hexdigest()[:24]+'.json.gz');
 if f.exists():ec[str(n)]=json.loads(gzip.decompress(f.read_bytes()))
 else:missing.append(n)
print('missing ECPP',len(missing),'known',len(ec),flush=True)
from concurrent.futures import ThreadPoolExecutor,as_completed
def batch(rows):
 cmd=['wsl','-d','Ubuntu','--cd','/mnt/e/PerfectNumbers/Research/Conserved2400/A/.tools','--','usr/bin/gp-2.17','-fq','-s','128M'];text='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in rows);r=subprocess.run(cmd,input=text.encode(),capture_output=True,check=True);out=[json.loads(x) for x in r.stdout.splitlines() if x.strip()];assert len(out)==len(rows),(r.stderr,len(out),len(rows));return {str(k):v for k,v in zip(rows,out)}
with ThreadPoolExecutor(max_workers=3) as pool:
 fs=[pool.submit(batch,missing[i:i+25]) for i in range(0,len(missing),25)]
 for fu in as_completed(fs):ec.update(fu.result());fn.write_text(json.dumps(ec,separators=(',',':')))
print('ECPP',len(ec))
