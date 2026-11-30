"""Harvest optional 19:46 coordinate divisors and their immediate true-emitter labels. No factor label or probable-prime output enters proof unvalidated."""
from pathlib import Path
import sys,json,time,requests,sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from Other46 import *
L=HERE/'LocalTool';dbfile=HERE/'Q46Hints.json'

def query():
 db=json.loads(dbfile.read_bytes()) if dbfile.exists() else {};roots={(q,d,y) for d,y in blocks(q,6)}|{(z,d,y) for z,cap in [(g0,28),(D,34)] for f in range(2,cap+1,2) for d,y in blocks(z,f)};ses=requests.Session();base=set()
 def put(z,d,y):
  k=f'{z}:{d}'
  if k not in db:
   try:
    a=ses.get('https://factordb.com/api',params={'query':str(y)},timeout=15);a.raise_for_status();r=a.json();fs=[[int(x),int(h)] for x,h in r['factors']];assert prod(x**h for x,h in fs)==y;db[k]=fs;dbfile.write_text(json.dumps(db));time.sleep(.35)
   except (requests.RequestException,AssertionError,ValueError,KeyError):return []
  return db[k]
 for z,d,y in sorted(roots):
  for r,h in put(z,d,y):
   if r not in (19,q,g0,D) and r.bit_length()<1400 and sp.isprime(r):base.add(r)
 print('forced base labels',len(base),flush=True)
 for z in sorted(base):
  for d in (3,5,7):
   if z.bit_length()*(d-1)<3000:put(z,d,dict(blocks(z,d-1))[d])
def candidates():
 raw=json.loads(dbfile.read_bytes());vs=set(emitgraph(True)[0]);ls=set();roots=set();edges=set()
 for k,fs in raw.items():
  z,d=map(int,k.split(':'));assert prod(a**h for a,h in fs)==dict(blocks(z,d-1))[d]
  for a,h in fs:
   if a in (19,q,g0,D,z) or a.bit_length()>=1400:continue
   if a in vs or a<2**64 and C.pc.prime64(a) or sp.isprime(a):
    if z in (q,g0,D):roots.add(a)
    else:edges.add((a,z))
    if a not in vs and a>=2**64:ls.add(a)
 return sorted(roots),sorted(edges),sorted(ls)
if __name__=='__main__':
 if sys.argv[1]=='query':query()
 else:
  rs,es,pr=candidates()
  if sys.argv[1]=='build':
   (L/'Q46.gp').write_text('default(parisizemax,3000000000);\n'+'\n'.join(f'print("CERT ",{z}," ",primecert({z}));' for z in pr)+'\nquit;\n');print('wanted',len(pr),'roots',len(rs),flush=True)
  else:
   ec={}
   for line in (L/'Q46.txt').read_text().splitlines():
    if not line.startswith('CERT '):continue
    _,k,s0=line.split(' ',2);n=z=int(k);ds=json.loads(s0)
    for row in ds:assert z==row[0];z=C.pc.level(*row)
    assert C.pc.prime64(z);ec[n]=ds
   vs=set(emitgraph(True)[0]);legal=lambda a:a in vs or a<2**64 and C.pc.prime64(a) or a in ec
   (HERE/'Q46.json').write_text(json.dumps({'roots':[a for a in rs if legal(a)],'edges':[(a,b) for a,b in es if legal(a) and legal(b)],'ec':ec}));print('certified',len(ec))
