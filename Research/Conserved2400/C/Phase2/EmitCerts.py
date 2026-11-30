"""Compile the read-only emitter hint archive to an independent bank, using validated certs only. Limit largest optional labels to 400 digits for reproducibility."""
from pathlib import Path
import sys,json,sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from ECGraph import *
L=HERE/'LocalTool'
def candidates():
 raw=json.loads((HERE/'EmitHints.json').read_bytes());vs,es,old=ecgraph(True);vs=set(vs);edges=set();ls=set()
 for k,re in raw.items():
  z,d=map(int,k.split(':'));assert z in vs and prod(a**h for a,h in re['factors'])==dict(blocks(z,d-1))[d]
  for a,h in re['factors']:
   if a in (p,s,t,19,z):continue
   if a in vs or a<2**64 and C.pc.prime64(a):edges.add((a,z))
   elif a.bit_length()<1200 and sp.isprime(a):edges.add((a,z));ls.add(a)
 return sorted(edges),sorted(ls)
if __name__=='__main__':
 es,ls=candidates()
 if sys.argv[1]=='build':
  (L/'Emit.gp').write_text('default(parisizemax,3000000000);\n'+'\n'.join(f'print("CERT ",{z}," ",primecert({z}));' for z in ls)+'\nquit;\n');print('targets',len(ls),'edges',len(es),flush=True)
 else:
  book={}
  for line in (L/'Emit.txt').read_text().splitlines():
   if not line.startswith('CERT '):continue
   _,k,s0=line.split(' ',2);z=n=int(k);l=json.loads(s0)
   for row in l:assert row[0]==n;n=C.pc.level(*row)
   assert C.pc.prime64(n);book[z]=l
  v=set(ecgraph(True)[0]);es=[(a,b) for a,b in es if a in book or a in v or a<2**64 and C.pc.prime64(a)];(HERE/'EmitCerts.json').write_text(json.dumps({'edges':es,'ec':book}));print('cert',len(book),'edges',len(es))
