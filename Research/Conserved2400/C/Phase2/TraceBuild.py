from pathlib import Path
import sys,json,sympy as sp
sys.path.insert(0,str(Path(__file__).resolve().parent));from EmitGraph import *
L=HERE/'LocalTool'
def candidates():
 raw=json.loads((HERE/'TraceDB.json').read_bytes());vs,es,ck=emitgraph(True);vs=set(vs);edges=set();ls=set()
 for k,r in raw.items():
  z,d=map(int,k.split(':'));assert z in vs and prod(a**h for a,h in r['factors'])==dict(blocks(z,d-1))[d]
  for a,h in r['factors']:
   if a in (p,s,t,19,z):continue
   if a in vs or a<2**64 and C.pc.prime64(a):edges.add((a,z))
   elif a.bit_length()<1500 and sp.isprime(a):edges.add((a,z));ls.add(a)
 return sorted(edges),sorted(ls)
if __name__=='__main__':
 es,ls=candidates()
 if sys.argv[1]=='build':
  (L/'Trace.gp').write_text('default(parisizemax,3000000000);\n'+'\n'.join(f'print("CERT ",{z}," ",primecert({z}));' for z in ls)+'\nquit;\n');print('wanted',len(ls),flush=True)
 else:
  ec={}
  for line in (L/'Trace.txt').read_text().splitlines():
   if line.startswith('CERT '):
    _,k,raw=line.split(' ',2);z=n=int(k);ds=json.loads(raw)
    for row in ds:assert z==row[0];z=C.pc.level(*row)
    assert C.pc.prime64(z);ec[n]=ds
  vs=set(emitgraph(True)[0]);es=[(a,b) for a,b in es if a in vs or a in ec or a<2**64 and C.pc.prime64(a)];(HERE/'TraceEC.json').write_text(json.dumps({'edges':es,'ec':ec}));print('chains',len(ec),'edges',len(es))
